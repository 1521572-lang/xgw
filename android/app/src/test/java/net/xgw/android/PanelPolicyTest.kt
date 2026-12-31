package net.xgw.android

import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class PanelPolicyTest {
    private val root = "https://appassets.androidplatform.net/assets/"

    @Test fun onlyLocalPageAndItsTwoResources() {
        assertTrue(PanelPolicy.allowsAsset("GET", root + "index.html", true))
        for (resource in listOf("app.js", "app.css")) {
            assertTrue(PanelPolicy.allowsAsset("GET", root + resource, false))
            assertFalse(PanelPolicy.allowsAsset("GET", root + resource, true))
        }
        assertFalse(PanelPolicy.allowsAsset("GET", PanelPolicy.PAGE, false))
        assertFalse(PanelPolicy.allowsAsset("POST", PanelPolicy.PAGE, true))
    }

    @Test fun noNavigationOrAssetAliases() {
        for (url in listOf(
            "http://appassets.androidplatform.net/assets/index.html",
            "https://appassets.androidplatform.net.example/assets/app.js",
            "file:///android_asset/index.html", "content://local/app.js", "data:text/html,test",
            root + "xray/geoip.dat", root + "../assets/app.js", root + "%61pp.js",
            root + "app.js?other", PanelPolicy.PAGE + "#fragment",
        )) {
            assertFalse(url, PanelPolicy.allowsAsset("GET", url, true))
            assertFalse(url, PanelPolicy.allowsAsset("GET", url, false))
        }
    }

    @Test fun signedRequestsUseOnlyTheTwoPageOperations() {
        assertTrue(PanelPolicy.allowsCall("GET", "/api/state", ""))
        assertTrue(PanelPolicy.allowsCall("POST", "/api/act", "{}"))
        assertFalse(PanelPolicy.allowsCall("GET", "/api/state", "{}"))
        assertFalse(PanelPolicy.allowsCall("POST", "/api/act", "  "))
        for (path in listOf(
            "/api/state/", "/api/state?x", "/api/state#x", "/api/../api/act", "/api/%61ct",
            "/api/pair", "/api/phone-config", "/api/records/a", "//example.invalid/api/state",
            "https://example.invalid/api/state", "/api/act\n",
        )) {
            assertFalse(path, PanelPolicy.allowsCall("GET", path, ""))
            assertFalse(path, PanelPolicy.allowsCall("POST", path, "{}"))
        }
        assertFalse(PanelPolicy.allowsCall("POST", "/api/state", "{}"))
        assertFalse(PanelPolicy.allowsCall("GET", "/api/act", ""))
        assertFalse(PanelPolicy.allowsCall("get", "/api/state", ""))
        assertFalse(PanelPolicy.allowsCall("DELETE", "/api/act", "{}"))
    }
}
