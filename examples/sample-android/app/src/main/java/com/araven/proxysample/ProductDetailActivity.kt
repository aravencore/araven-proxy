package com.araven.proxysample

import android.graphics.BitmapFactory
import android.os.Bundle
import android.util.Log
import android.widget.ImageView
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import kotlin.concurrent.thread

class ProductDetailActivity : AppCompatActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_product_detail)
        val productId = intent.getIntExtra("id", 1)
        val title = findViewById<TextView>(R.id.title)
        val detail = findViewById<TextView>(R.id.detail)
        val image = findViewById<ImageView>(R.id.image)

        thread {
            try {
                val product = Api.get("/products/$productId")
                val bytes = Api.getBytes("/products/$productId/image")
                val bitmap = BitmapFactory.decodeByteArray(bytes, 0, bytes.size)
                runOnUiThread {
                    title.text = product.getString("title")
                    detail.text = product.optString("description")
                    image.setImageBitmap(bitmap)
                }
            } catch (error: Exception) {
                Log.e("AravenSample", "Product detail failed: ${error.message}", error)
                runOnUiThread { detail.text = error.message }
            }
        }
    }
}
