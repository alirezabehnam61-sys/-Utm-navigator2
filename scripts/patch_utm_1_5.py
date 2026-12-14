from pathlib import Path
import re, sys

root = Path(sys.argv[1])
html_path = root / "app/src/main/assets/index.html"
s = html_path.read_text(encoding="utf-8")

def replace_once(old, new, label):
    global s
    if old not in s:
        raise SystemExit("Patch anchor not found: " + label)
    s = s.replace(old, new, 1)

replace_once(
'<button class="dark" title="راهنمای صوتی" onclick="toggleVoice()">🔊</button><button class="dark" title="نقشه ماهواره‌ای" onclick="toggleSatellite()">▧</button>',
'<button class="dark" id="voiceHeaderBtn" title="آزمایش صدای فارسی" onclick="testVoice()">🔊</button><button class="dark" id="satelliteBtn" title="تغییر نقشه معمولی و ماهواره‌ای" onclick="toggleSatellite()">ماهواره</button>',
'header controls')
replace_once(
'.head-actions button{width:38px;height:36px;padding:0;margin:0;font-size:18px}',
'.head-actions button{min-width:38px;height:36px;padding:0 10px;margin:0;font-size:12px;white-space:nowrap}',
'satellite button css')
replace_once(
'''  <div class="actions"><button onclick="setDestinationFromUtm()">ثبت مقصد</button><button class="secondary" onclick="saveDestination()">ذخیره نقطه</button></div>
  <p class="hint">برای تبدیل مختصات جغرافیایی به UTM یا مدیریت فایل نقاط، صفحه «ابزارها» را باز کنید.</p>''',
'''  <div class="actions"><button onclick="setDestinationFromUtm()">ثبت مقصد</button><button class="secondary" onclick="saveDestination()">ذخیره نقطه</button></div>
  <div class="street-search" style="margin-top:12px;padding-top:10px;border-top:1px solid #e4ecef"><b style="font-size:13px">جست‌وجوی مقصد با نام خیابان یا نشانی</b><div class="fieldrow" style="margin-top:7px"><div class="field"><input id="streetQuery" placeholder="مثلاً خیابان زند، شیراز" autocomplete="off"></div><button style="min-width:76px" onclick="searchStreet()">جست‌وجو</button></div><div id="streetResults" class="hint" aria-live="polite">نام خیابان و شهر را وارد کنید؛ سپس نتیجه درست را انتخاب کنید.</div><small style="display:block;color:#718096;margin-top:5px">جست‌وجوی مکان با داده‌های OpenStreetMap و Nominatim</small></div>
  <details style="margin-top:12px;border-top:1px solid #e4ecef;padding-top:10px" open><summary style="font-size:13px;font-weight:bold;color:#15566a;cursor:pointer">تبدیل مختصات (UTM ↔ جغرافیایی)</summary>
   <div class="fieldrow"><div class="field"><label>زون UTM</label><input id="convZone" inputmode="numeric" value="39"></div><div class="field"><label>نیم‌کره</label><select id="convHem"><option value="N">شمالی</option><option value="S">جنوبی</option></select></div></div>
   <div class="fieldrow"><div class="field"><label>شرقی (X)</label><input id="convX" inputmode="decimal" placeholder="542360"></div><div class="field"><label>شمالی (Y)</label><input id="convY" inputmode="decimal" placeholder="3278450"></div></div>
   <button style="width:100%;margin-top:8px" onclick="convertUtmToGeo()">تبدیل UTM به جغرافیایی</button><p id="utmToGeoResult" class="hint">عرض و طول جغرافیایی در این قسمت نمایش داده می‌شود.</p>
   <div class="fieldrow"><div class="field"><label>عرض جغرافیایی</label><input id="convLat" inputmode="decimal" placeholder="29.5918"></div><div class="field"><label>طول جغرافیایی</label><input id="convLon" inputmode="decimal" placeholder="52.5837"></div></div>
   <button class="secondary" style="width:100%;margin-top:8px" onclick="convertGeoToUtm()">تبدیل جغرافیایی به UTM</button><p id="geoToUtmResult" class="hint">زون، نیم‌کره و مختصات UTM نمایش داده می‌شود.</p>
  </details>
  <p class="hint">این تبدیل‌ها بر مبنای WGS84 انجام می‌شوند. برای تعیین مقصد، از دکمه «ثبت مقصد» استفاده کنید.</p>''',
'coordinate conversion panel')

replace_once(
"const sat=L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',{maxZoom:19,attribution:'Tiles © Esri'});",
"""let satHostIndex=0,satFallbackUsed=false;
const satHosts=[
 'https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}'
];
let sat=L.tileLayer(satHosts[satHostIndex],{maxZoom:19,attribution:'Imagery © Esri, Maxar, Earthstar Geographics, and the GIS User Community'});""",
'satellite layer source')

replace_once(
'function toggleSatellite(){if(satelliteOn){map.removeLayer(sat);osm.addTo(map);satelliteOn=false}else{map.removeLayer(osm);sat.addTo(map);satelliteOn=true}}',
'''function bindSatelliteEvents(layer){layer.on('tileerror',()=>{if(!satelliteOn)return;if(!satFallbackUsed){satFallbackUsed=true;status('در حال تلاش مجدد برای دریافت تصویر','در حال اتصال به سرور جایگزین Esri...');map.removeLayer(sat);satHostIndex=1-satHostIndex;sat=L.tileLayer(satHosts[satHostIndex],{maxZoom:19,attribution:'Imagery © Esri, Maxar, Earthstar Geographics, and the GIS User Community'});bindSatelliteEvents(sat);sat.addTo(map)}else{status('تصویر ماهواره‌ای در دسترس نیست','هر دو سرور Esri پاسخ ندادند؛ اتصال اینترنت یا محدودیت شبکه را بررسی کنید.')}});layer.on('load',()=>{if(satelliteOn)status('تصویر ماهواره‌ای فعال شد','تصاویر ماهواره‌ای Esri بارگذاری شدند.')})}
bindSatelliteEvents(sat);
function toggleSatellite(){if(satelliteOn){map.removeLayer(sat);osm.addTo(map);satelliteOn=false;$('satelliteBtn').textContent='ماهواره';status('نقشه معمولی فعال شد','نقشه خیابانی OpenStreetMap')}else{satFallbackUsed=false;map.removeLayer(osm);sat.addTo(map);satelliteOn=true;$('satelliteBtn').textContent='نقشه معمولی';status('در حال بارگذاری تصویر ماهواره‌ای','در حال دریافت تصاویر از Esri...')}setTimeout(()=>map.invalidateSize(),150)}''',
'satellite behavior')

replace_once(
"function latLonToUtm(lat,lon){const z=Math.floor((lon+180)/6)+1,h=lat>=0?'N':'S',xy=proj4('+proj=longlat +datum=WGS84 +no_defs',utmDef(z,h),[lon,lat]);return{x:xy[0],y:xy[1],zone:z,hem:h}}",
"function latLonToUtm(lat,lon){const z=Math.min(60,Math.floor((lon+180)/6)+1),h=lat>=0?'N':'S',xy=proj4('+proj=longlat +datum=WGS84 +no_defs',utmDef(z,h),[lon,lat]);return{x:xy[0],y:xy[1],zone:z,hem:h}}",
'UTM zone edge')

pattern = r"function convertGeo\(\)\{.*?\}\nfunction markerIcon"
new_functions = """function convertGeo(){const lat=Number($('lat').value),lon=Number($('lon').value);if(!Number.isFinite(lat)||!Number.isFinite(lon)||lat>84||lat< -80||Math.abs(lon)>180){alert('برای UTM عرض باید بین 80- تا 84+ و طول بین 180- تا 180+ باشد.');return}const p=latLonToUtm(lat,lon);$('convertResult').textContent='زون '+p.zone+p.hem+' | X: '+p.x.toFixed(3)+' | Y: '+p.y.toFixed(3)}
function convertUtmToGeo(){const x=Number($('convX').value),y=Number($('convY').value),z=Number($('convZone').value),h=$('convHem').value;if(!Number.isFinite(x)||!Number.isFinite(y)||x<=0||y<=0||!Number.isInteger(z)||z<1||z>60){alert('مختصات شرقی، شمالی و زون را درست وارد کنید.');return}try{const p=utmToLatLon(x,y,z,h);$('utmToGeoResult').textContent='عرض: '+p.lat.toFixed(8)+'° | طول: '+p.lon.toFixed(8)+'°';$('convLat').value=p.lat.toFixed(8);$('convLon').value=p.lon.toFixed(8)}catch(e){$('utmToGeoResult').textContent='تبدیل انجام نشد؛ زون و مختصات را بررسی کنید.'}}
function convertGeoToUtm(){const lat=Number($('convLat').value),lon=Number($('convLon').value);if(!Number.isFinite(lat)||!Number.isFinite(lon)||lat>84||lat< -80||Math.abs(lon)>180){alert('برای UTM عرض باید بین 80- تا 84+ و طول بین 180- تا 180+ باشد.');return}try{const p=latLonToUtm(lat,lon);$('geoToUtmResult').textContent='زون '+p.zone+p.hem+' | X: '+p.x.toFixed(3)+' متر | Y: '+p.y.toFixed(3)+' متر';$('convZone').value=p.zone;$('convHem').value=p.hem;$('convX').value=p.x.toFixed(3);$('convY').value=p.y.toFixed(3)}catch(e){$('geoToUtmResult').textContent='تبدیل انجام نشد؛ مختصات را بررسی کنید.'}}
async function searchStreet(){const q=$('streetQuery').value.trim(),box=$('streetResults');if(q.length<3){box.textContent='نام خیابان و شهر را کامل‌تر وارد کنید.';return}box.textContent='در حال جست‌وجو...';try{const url='https://nominatim.openstreetmap.org/search?format=jsonv2&addressdetails=1&limit=6&accept-language=fa,en&q='+encodeURIComponent(q);const r=await fetch(url,{headers:{'Accept':'application/json'}});if(!r.ok)throw Error('search http '+r.status);const rows=await r.json();box.replaceChildren();if(!rows.length){box.textContent='مکانی پیدا نشد؛ نام شهر یا منطقه را هم اضافه کنید.';return}rows.forEach(item=>{const b=document.createElement('button');b.type='button';b.className='secondary';b.style.cssText='display:block;width:100%;text-align:right;margin:5px 0;white-space:normal';b.textContent=item.display_name;b.addEventListener('click',()=>{const lat=Number(item.lat),lon=Number(item.lon);if(!Number.isFinite(lat)||!Number.isFinite(lon))return;setDestination({lat,lon});$('streetQuery').value=item.display_name;box.textContent='مقصد انتخاب شد: '+item.display_name;toggleCoord(false)});box.appendChild(b)})}catch(e){box.textContent='جست‌وجو انجام نشد؛ اتصال اینترنت را بررسی و دوباره تلاش کنید.';}}
function markerIcon"""
s, n = re.subn(pattern, new_functions, s, count=1, flags=re.S)
if n != 1:
    raise SystemExit("Patch anchor not found: coordinate conversion functions")

replace_once(
"function testVoice(){voiceOn=true;$('voiceToggle').textContent='صدای راهنما: روشن';speak('راهنمای صوتی فارسی فعال است. مسیر را با دقت دنبال کنید.')}",
"""function testVoice(){voiceOn=true;$('voiceToggle').textContent='صدای راهنما: روشن';const message='راهنمای صوتی فارسی فعال است. مسیر را با دقت دنبال کنید.';if(window.AndroidBridge){try{const result=window.AndroidBridge.speechStatus();if(result&&result!=='READY'){status('صدای فارسی آماده نیست',result);alert(result);return}}catch(e){}}lastSpoken='';speak(message);status('آزمایش صدای فارسی','اگر صدایی نشنیدید، موتور گفتار فارسی گوشی را نصب یا فعال کنید.')}""",
'speech diagnostic')

html_path.write_text(s, encoding="utf-8")

kotlin_path = root / "app/src/main/java/com/example/utmnavigator/MainActivity.kt"
k = kotlin_path.read_text(encoding="utf-8")
old_speak = '''        fun speakFa(message: String) {
            runOnUiThread {
                if (ttsReady) tts?.speak(message, TextToSpeech.QUEUE_FLUSH, null, "utm-nav-guidance")
                else Toast.makeText(this@MainActivity, "صدای فارسی روی گوشی در دسترس نیست؛ موتور گفتار فارسی را نصب کنید.", Toast.LENGTH_LONG).show()
            }
        }'''
new_speak = '''        fun speakFa(message: String) {
            runOnUiThread {
                if (ttsReady) tts?.speak(message, TextToSpeech.QUEUE_FLUSH, null, "utm-nav-guidance")
                else Toast.makeText(this@MainActivity, speechStatus(), Toast.LENGTH_LONG).show()
            }
        }
        @JavascriptInterface
        fun speechStatus(): String {
            return if (ttsReady) "READY" else "صدای فارسی در موتور گفتار گوشی فعال نیست. تنظیمات اندروید ← تبدیل نوشتار به گفتار را باز کنید و موتور دارای زبان فارسی را نصب یا انتخاب کنید."
        }'''
if old_speak not in k:
    raise SystemExit("Patch anchor not found: Android TTS bridge")
k = k.replace(old_speak, new_speak, 1)
k = k.replace('''                ttsReady = languageResult != TextToSpeech.LANG_MISSING_DATA &&
                    languageResult != TextToSpeech.LANG_NOT_SUPPORTED''',
'''                ttsReady = languageResult != null && languageResult >= TextToSpeech.LANG_AVAILABLE''', 1)
k = k.replace('''        web.settings.apply {
            mixedContentMode = WebSettings.MIXED_CONTENT_NEVER_ALLOW''',
'''        web.settings.apply {
            mixedContentMode = WebSettings.MIXED_CONTENT_NEVER_ALLOW
            loadsImagesAutomatically = true
            blockNetworkImage = false
            blockNetworkLoads = false''', 1)
kotlin_path.write_text(k, encoding="utf-8")

gradle_path = root / "app/build.gradle"
g = gradle_path.read_text(encoding="utf-8")
g = re.sub(r"versionCode\s+\d+;\s*versionName\s+'[^']+'", "versionCode 8; versionName '1.7'", g, count=1)
gradle_path.write_text(g, encoding="utf-8")

print("UTM Navigator 1.5 patch applied.")
