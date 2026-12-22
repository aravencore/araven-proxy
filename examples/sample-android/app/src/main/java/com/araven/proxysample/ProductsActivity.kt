package com.araven.proxysample

import android.content.Intent
import android.os.Bundle
import android.util.Log
import android.widget.ArrayAdapter
import android.widget.Button
import android.widget.ListView
import androidx.appcompat.app.AppCompatActivity
import kotlin.concurrent.thread

class ProductsActivity : AppCompatActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_products)
        val list = findViewById<ListView>(R.id.productList)
        val titles = mutableListOf<String>()
        val ids = mutableListOf<Int>()
        val adapter = ArrayAdapter(this, android.R.layout.simple_list_item_1, titles)
        list.adapter = adapter

        findViewById<Button>(R.id.logout).setOnClickListener {
            thread {
                try {
                    Api.post("/logout", null)
                } catch (_: Exception) {
                }
                Session.token = null
                runOnUiThread { finish() }
            }
        }

        list.setOnItemClickListener { _, _, position, _ ->
            val intent = Intent(this, ProductDetailActivity::class.java)
            intent.putExtra("id", ids[position])
            startActivity(intent)
        }

        thread {
            try {
                val products = Api.get("/products").getJSONArray("products")
                titles.clear()
                ids.clear()
                for (index in 0 until products.length()) {
                    val item = products.getJSONObject(index)
                    ids.add(item.getInt("id"))
                    titles.add("${item.getString("title")}  $${item.getDouble("price")}")
                }
                runOnUiThread { adapter.notifyDataSetChanged() }
            } catch (error: Exception) {
                Log.e("AravenSample", "Products failed: ${error.message}", error)
                runOnUiThread { titles.add(error.message ?: "Failed to load products"); adapter.notifyDataSetChanged() }
            }
        }
    }
}
