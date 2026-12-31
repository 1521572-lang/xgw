import com.android.build.api.variant.ApplicationAndroidComponentsExtension
import org.jetbrains.kotlin.gradle.dsl.JvmTarget
import java.security.KeyStore
import java.security.MessageDigest
import java.util.zip.ZipFile

plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

// Официальные архивы Xray-core 26.11.9 для двух ABI. Свойство xgw.xrayDir
// задаёт каталог архивов. Сборка сверяет SHA-256 и извлекает xray, geoip.dat и geosite.dat.
val xrayDir = providers.gradleProperty("xgw.xrayDir").getOrElse("C:/toolchain/xray/26.11.9")
val xrayArchives = mapOf(
    "arm64-v8a" to ("Xray-android-arm64-v8a" to "edcefc25b9b3195b11e18624c8269a969d6aabc39c6298a9a5ab29de15d46f3b"),
    "x86_64" to ("Xray-android-amd64" to "48c266cdb9660dade968814e2f91d84e6aff534b7c3762ca3e385fb8aa475bd8"),
)

/** Распаковка Xray из архива: проверка SHA-256, затем xray → <abi>/libxray.so или файлы geo*.dat. */
abstract class UnpackXray : DefaultTask() {
    @get:Input abstract val root: Property<String>
    @get:Input abstract val archives: MapProperty<String, String>
    @get:Input abstract val digests: MapProperty<String, String>
    @get:Input abstract val assetsOnly: Property<Boolean>
    @get:OutputDirectory abstract val outputDir: DirectoryProperty

    @get:InputFiles
    @get:PathSensitive(PathSensitivity.RELATIVE)
    val inputArchives: List<File>
        get() = archives.get().values.map { archiveFile(it) }

    private fun archiveFile(name: String) = File(root.get(), "$name/$name.zip")

    @TaskAction
    fun unpack() {
        val out = outputDir.get().asFile
        out.deleteRecursively()
        for ((abi, name) in archives.get()) {
            val zip = archiveFile(name)
            if (!zip.isFile) throw GradleException("нет архива Xray $zip (свойство xgw.xrayDir)")
            val digest = MessageDigest.getInstance("SHA-256").digest(zip.readBytes())
                .joinToString("") { "%02x".format(it) }
            if (digest != digests.get()[abi]) throw GradleException("SHA-256 архива $zip не совпал")
            val wanted = if (assetsOnly.get()) {
                listOf("geoip.dat", "geosite.dat").associateWith { File(out, "xray/$it") }
            } else {
                mapOf("xray" to File(out, "$abi/libxray.so"))
            }
            ZipFile(zip).use { archive ->
                for ((entry, target) in wanted) {
                    target.parentFile.mkdirs()
                    archive.getInputStream(archive.getEntry(entry)).use { input ->
                        target.outputStream().use { input.copyTo(it) }
                    }
                }
            }
            if (assetsOnly.get()) break
        }
    }
}

val unpackXrayLibs = tasks.register<UnpackXray>("unpackXrayLibs") {
    root.set(xrayDir)
    archives.set(xrayArchives.mapValues { it.value.first })
    digests.set(xrayArchives.mapValues { it.value.second })
    assetsOnly.set(false)
    outputDir.set(layout.buildDirectory.dir("generated/xray/jniLibs"))
}
val unpackXrayAssets = tasks.register<UnpackXray>("unpackXrayAssets") {
    root.set(xrayDir)
    archives.set(xrayArchives.mapValues { it.value.first })
    digests.set(xrayArchives.mapValues { it.value.second })
    assetsOnly.set(true)
    outputDir.set(layout.buildDirectory.dir("generated/xray/assets"))
}

abstract class VerifyXgwReleaseSigning : DefaultTask() {
    @get:Input abstract val problem: Property<String>

    @TaskAction
    fun verify() {
        val message = problem.get()
        if (message.isNotEmpty()) throw GradleException(message)
    }
}

val signingNames = listOf(
    "XGW_ANDROID_KEYSTORE", "XGW_ANDROID_STORE_PASSWORD", "XGW_ANDROID_KEY_ALIAS",
    "XGW_ANDROID_KEY_PASSWORD", "XGW_ANDROID_CERT_SHA256",
)
// Do not read or pass signing secrets to AGP when configuration caching is enabled.
val signingCacheEnabled = gradle.startParameter.isConfigurationCacheRequested
val releaseValues = if (signingCacheEnabled) emptyMap() else signingNames.mapNotNull { name ->
    providers.environmentVariable(name).orNull?.takeIf { it.isNotBlank() }?.let { name to it }
}.toMap()
val missingSigning = signingNames.filterNot { it in releaseValues }
val releaseStore = releaseValues["XGW_ANDROID_KEYSTORE"]?.let { File(it) }
val expectedCert = releaseValues["XGW_ANDROID_CERT_SHA256"]?.lowercase()
val repoRoot = rootProject.projectDir.parentFile.canonicalFile.toPath()

val injectedSigning = listOf("store.file", "store.password", "key.alias", "key.password").any {
    providers.gradleProperty("android.injected.signing.$it").isPresent
}
val signingProblem = when {
    injectedSigning -> "Для XGW release используйте XGW_ANDROID_* вместо android.injected.signing.*"
    signingCacheEnabled -> "Для подписи XGW release нужен --no-configuration-cache"
    missingSigning.isNotEmpty() -> "Для подписи XGW release задайте: " + missingSigning.joinToString()
    releaseStore == null || !releaseStore.isAbsolute || !releaseStore.isFile ||
        releaseStore.canonicalFile.toPath().startsWith(repoRoot) ->
        "XGW_ANDROID_KEYSTORE должен указывать на файл вне репозитория по абсолютному пути"
    expectedCert == null || !expectedCert.matches(Regex("[0-9a-f]{64}")) ->
        "XGW_ANDROID_CERT_SHA256 должен содержать 64 шестнадцатеричных символа"
    else -> {
        val keyStore = runCatching {
            val password = releaseValues.getValue("XGW_ANDROID_STORE_PASSWORD").toCharArray()
            try {
                KeyStore.getInstance(releaseStore, password)
            } finally {
                password.fill('\u0000')
            }
        }.getOrNull()
        val alias = releaseValues.getValue("XGW_ANDROID_KEY_ALIAS")
        val certificate = keyStore?.getCertificate(alias)
        val actual = certificate?.encoded?.let {
            MessageDigest.getInstance("SHA-256").digest(it).joinToString("") { byte -> "%02x".format(byte) }
        }
        when {
            keyStore == null -> "Не удалось открыть keystore для подписи XGW release"
            !keyStore.isKeyEntry(alias) || actual == null -> "В keystore нет ключа с указанным alias"
            actual != expectedCert -> "SHA-256 сертификата ключа XGW release не совпал"
            else -> ""
        }
    }
}

val verifyXgwReleaseSigning = tasks.register<VerifyXgwReleaseSigning>("verifyXgwReleaseSigning") {
    problem.set(signingProblem)
}
tasks.matching { it.name in setOf("packageRelease", "packageReleaseBundle", "validateSigningRelease") }
    .configureEach { dependsOn(verifyXgwReleaseSigning) }

val xgwVersionCode = providers.gradleProperty("xgw.versionCode").getOrElse("9").let {
    it.toIntOrNull()?.takeIf { code -> code in 9..2_100_000_000 }
        ?: throw GradleException("xgw.versionCode должен быть целым числом от 9 до 2100000000")
}

android {
    namespace = "net.xgw.android"
    compileSdk = 36
    ndkVersion = "28.2.13676358"
    defaultConfig {
        applicationId = "net.xgw.android"
        minSdk = 30
        targetSdk = 36
        versionCode = xgwVersionCode
        versionName = "0.2.0"
    }
    signingConfigs {
        create("xgwRelease") {
            if (signingProblem.isEmpty()) {
                storeFile = releaseStore
                storePassword = releaseValues.getValue("XGW_ANDROID_STORE_PASSWORD")
                keyAlias = releaseValues.getValue("XGW_ANDROID_KEY_ALIAS")
                keyPassword = releaseValues.getValue("XGW_ANDROID_KEY_PASSWORD")
            }
        }
    }
    buildTypes {
        getByName("debug") {
            // Только для эмулятора: шлюз-демо по http://10.0.2.2 (tests/panel_demo.py --app-port).
            buildConfigField("boolean", "DEV_HTTP", "true")
            applicationIdSuffix = ".dev"
            ndk { abiFilters += listOf("arm64-v8a", "x86_64") }
        }
        getByName("release") {
            buildConfigField("boolean", "DEV_HTTP", "false")
            isMinifyEnabled = false
            signingConfig = signingConfigs.getByName("xgwRelease")
            // Телефон заказчика — Galaxy S25 Ultra (arm64); x86_64 — только эмулятору.
            ndk { abiFilters += listOf("arm64-v8a") }
        }
    }
    externalNativeBuild {
        cmake {
            path = file("src/main/cpp/CMakeLists.txt")
            version = "3.22.1"
        }
    }
    packaging {
        // Xray запускается файлом из каталога библиотек: он должен лежать там распакованным.
        jniLibs { useLegacyPackaging = true }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    buildFeatures {
        buildConfig = true
    }
}

extensions.getByType(ApplicationAndroidComponentsExtension::class.java).onVariants { variant ->
    variant.sources.jniLibs?.addGeneratedSourceDirectory(unpackXrayLibs, UnpackXray::outputDir)
    variant.sources.assets?.addGeneratedSourceDirectory(unpackXrayAssets, UnpackXray::outputDir)
}

kotlin {
    compilerOptions {
        jvmTarget = JvmTarget.JVM_17
    }
}

dependencies {
    implementation("androidx.webkit:webkit:1.15.0")
    testImplementation("junit:junit:4.13.2")
    // Сканер QR из Google Play services: окно камеры даёт система, разрешения на камеру
    // приложению не нужно (решение заказчика 20.10.2026).
    implementation("com.google.android.gms:play-services-code-scanner:16.1.0")
}
