package com.araven.proxysample

import android.content.Intent
import android.os.Bundle
import android.util.Log
import android.widget.Button
import android.widget.EditText
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import org.json.JSONObject
import kotlin.concurrent.thread

class MainActivity : AppCompatActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
        val prefs = getSharedPreferences("araven_sample", MODE_PRIVATE)
        val baseUrl = findViewById<EditText>(R.id.baseUrl)
        val username = findViewById<EditText>(R.id.username)
        val password = findViewById<EditText>(R.id.password)
        val status = findViewById<TextView>(R.id.status)
        Session.baseUrl = prefs.getString("baseUrl", Session.defaultBaseUrl()) ?: Session.defaultBaseUrl()
        baseUrl.setText(Session.baseUrl)

        findViewById<Button>(R.id.login).setOnClickListener {
            Session.baseUrl = Session.normalizeBaseUrl(baseUrl.text.toString())
            baseUrl.setText(Session.baseUrl)
            prefs.edit().putString("baseUrl", Session.baseUrl).apply()
            status.text = "Checking ${Session.baseUrl}/health …"
            Log.i(TAG, "Login tapped baseUrl=${Session.baseUrl}")
            thread {
                try {
                    val health = Api.get("/health", token = null)
                    Log.i(TAG, "Health ok: $health")
                    runOnUiThread { status.text = "Signing in…" }
                    val payload = JSONObject()
                        .put("username", username.text.toString())
                        .put("password", password.text.toString())
                    val result = Api.post("/login", payload.toString(), token = null)
                    Session.token = result.getString("token")
                    Api.get("/me")
                    runOnUiThread {
                        startActivity(Intent(this, ProductsActivity::class.java))
                    }
                } catch (error: Exception) {
                    Log.e(TAG, "Login failed: ${error.message}", error)
                    runOnUiThread { status.text = error.message }
                }
            }
        }
    }

    companion object {
        private const val TAG = "AravenSample"
    }
}
