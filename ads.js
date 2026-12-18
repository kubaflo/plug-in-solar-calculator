// Google AdSense. Ads stay off until you paste your publisher ID below
// (AdSense → Account → Account information, looks like "ca-pub-1234567890123456"),
// and add the same ID to ads.txt. Ad placement is handled by AdSense Auto ads:
// turn them on for this site in AdSense → Ads → By site.
const ADSENSE_CLIENT = "";

if (/^ca-pub-\d{10,}$/.test(ADSENSE_CLIENT)) {
  const s = document.createElement("script");
  s.async = true;
  s.crossOrigin = "anonymous";
  s.src = "https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=" + ADSENSE_CLIENT;
  document.head.appendChild(s);
}
