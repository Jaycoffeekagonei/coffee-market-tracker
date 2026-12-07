package com.northend.market;
import android.app.Activity; import android.os.Bundle; import android.webkit.*; import android.content.Intent; import android.net.Uri; import android.view.View;
public class MainActivity extends Activity {
 WebView web;
 @Override public void onCreate(Bundle b){super.onCreate(b); web=new WebView(this); web.setFitsSystemWindows(true); setContentView(web); web.getSettings().setJavaScriptEnabled(true); web.getSettings().setDomStorageEnabled(true); web.getSettings().setAllowFileAccess(false); web.getSettings().setAllowContentAccess(false); web.setWebChromeClient(new WebChromeClient()); web.setWebViewClient(new WebViewClient(){@Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r){String u=r.getUrl().toString(); if(u.startsWith("https://")){startActivity(new Intent(Intent.ACTION_VIEW,Uri.parse(u)));return true;}return !u.startsWith("file:///android_asset/");}}); web.loadUrl("file:///android_asset/index.html"); }
}
