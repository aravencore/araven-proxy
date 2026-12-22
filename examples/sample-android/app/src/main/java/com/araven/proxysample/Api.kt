package com.araven.proxysample

import android.os.Build
import android.util.Log
import org.json.JSONObject
import java.io.BufferedReader
import java.io.InputStreamReader
import java.net.HttpURLConnection
import java.net.URL

object Session {
    var baseUrl: String = defaultBaseUrl()
    var token: String? = null

    fun defaultBaseUrl(): String {
        return if (isEmulator()) "http://10.0.2.2:8095" else "http://192.168.0.193:8095"
    }

    fun normalizeBaseUrl(raw: String): String {
        var value = raw.trim().trimEnd('/')
        if (value.isEmpty()) {
            return value
        }
        if (!value.startsWith("http://") && !value.startsWith("https://")) {
            value = "http://$value"
        }
        return value
    }

    private fun isEmulator(): Boolean {
        return Build.FINGERPRINT.startsWith("generic") ||
            Build.FINGERPRINT.startsWith("unknown") ||
            Build.MODEL.contains("google_sdk", ignoreCase = true) ||
            Build.MODEL.contains("Emulator", ignoreCase = true) ||
            Build.MODEL.contains("Android SDK built for", ignoreCase = true) ||
            Build.MANUFACTURER.contains("Genymotion", ignoreCase = true) ||
            (Build.BRAND.startsWith("generic") && Build.DEVICE.startsWith("generic")) ||
            Build.PRODUCT.contains("sdk", ignoreCase = true)
    }
}

object Api {
    private const val TAG = "AravenSample"

    fun post(path: String, body: String?, token: String? = Session.token): JSONObject {
        val connection = open(path, "POST", token)
        if (body != null) {
            connection.doOutput = true
            connection.setRequestProperty("Content-Type", "application/json")
            connection.outputStream.use { it.write(body.toByteArray()) }
        }
        return JSONObject(read(connection, "POST", path))
    }

    fun get(path: String, token: String? = Session.token): JSONObject {
        return JSONObject(read(open(path, "GET", token), "GET", path))
    }

    fun getBytes(path: String): ByteArray {
        val started = System.currentTimeMillis()
        val url = urlFor(path)
        Log.i(TAG, "GET $url")
        return try {
            val connection = open(path, "GET", Session.token)
            val code = connection.responseCode
            val bytes = if (code >= 400) {
                val error = connection.errorStream?.use { it.readBytes() } ?: ByteArray(0)
                throw IllegalStateException("HTTP $code: ${error.toString(Charsets.UTF_8)}")
            } else {
                connection.inputStream.use { it.readBytes() }
            }
            Log.i(TAG, "HTTP $code GET $url ${System.currentTimeMillis() - started}ms bytes=${bytes.size}")
            bytes
        } catch (error: Exception) {
            Log.e(TAG, "FAIL GET $url ${System.currentTimeMillis() - started}ms ${error.javaClass.simpleName}: ${error.message}", error)
            throw wrap(url, error)
        }
    }

    private fun open(path: String, method: String, token: String?): HttpURLConnection {
        val url = urlFor(path)
        Log.i(TAG, "$method $url token=${if (token.isNullOrBlank()) "none" else "set"}")
        val connection = URL(url).openConnection() as HttpURLConnection
        connection.requestMethod = method
        connection.connectTimeout = 15000
        connection.readTimeout = 15000
        connection.instanceFollowRedirects = true
        if (!token.isNullOrBlank()) {
            connection.setRequestProperty("Authorization", "Bearer $token")
        }
        return connection
    }

    private fun read(connection: HttpURLConnection, method: String, path: String): String {
        val started = System.currentTimeMillis()
        val url = urlFor(path)
        return try {
            val code = connection.responseCode
            val stream = if (code >= 400) connection.errorStream else connection.inputStream
            val text = if (stream == null) {
                ""
            } else {
                BufferedReader(InputStreamReader(stream)).use { it.readText() }
            }
            val preview = if (text.length > 300) text.take(300) + "…" else text
            Log.i(TAG, "HTTP $code $method $url ${System.currentTimeMillis() - started}ms body=$preview")
            if (code >= 400) {
                throw IllegalStateException("HTTP $code: $text")
            }
            text
        } catch (error: Exception) {
            Log.e(TAG, "FAIL $method $url ${System.currentTimeMillis() - started}ms ${error.javaClass.simpleName}: ${error.message}", error)
            throw wrap(url, error)
        }
    }

    private fun urlFor(path: String): String {
        return Session.normalizeBaseUrl(Session.baseUrl) + path
    }

    private fun wrap(url: String, error: Exception): Exception {
        if (error is IllegalStateException && error.message?.startsWith("HTTP ") == true) {
            return error
        }
        return IllegalStateException("${error.javaClass.simpleName} for $url: ${error.message}", error)
    }
}
