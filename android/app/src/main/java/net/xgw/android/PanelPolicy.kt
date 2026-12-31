package net.xgw.android

/** Проверяем исходную строку целиком: без декодирования, нормализации или проверки префикса. */
internal object PanelPolicy {
    private const val ROOT = "https://appassets.androidplatform.net/assets/"
    const val PAGE = ROOT + "index.html"

    fun allowsAsset(method: String, url: String, mainFrame: Boolean): Boolean {
        if (method != "GET") return false
        return if (mainFrame) url == PAGE else url == ROOT + "app.js" || url == ROOT + "app.css"
    }

    // Остальные запросы (привязка, конфиг и запись) формирует только нативный код.
    fun allowsCall(method: String, path: String, body: String): Boolean = when (method) {
        "GET" -> path == "/api/state" && body.isEmpty()
        "POST" -> path == "/api/act" && body.isNotBlank()
        else -> false
    }
}
