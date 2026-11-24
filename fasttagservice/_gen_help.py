#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate the Roman-Hindi (Hinglish) help cluster at /help/.

Most Indian drivers search Hindi in Latin script, not Devanagari: "fastag kaise
banaye" is typed far more often than "फास्टैग कैसे बनवाएं". Those queries cannot
be served by the Devanagari pages under /hi/ (different script) and they are a
poor match for the English service pages (different intent -- the searcher wants
an explanation, not a product page).

So these are question pages, not service pages. Each one answers a single
question a driver actually types, in the words they type it in. They are
deliberately NOT hreflang-paired with anything: they are not translations of the
service pages, they are different content, and claiming otherwise would collapse
them into a duplicate cluster.

lang="hi-Latn" is the honest value -- Hindi written in Latin script. It also
keeps the Devanagari webfont override in style.css (html[lang="hi"]) from firing,
so these pages load the normal Latin fonts.

The nav and footer are lifted from a live English page at build time so this
section can never drift out of sync with the rest of the site.
"""
import pathlib, html, json, re

SRC = pathlib.Path("services/fastag-status-check.html").read_text()
NAV = SRC[SRC.index('<nav class="navbar"'):SRC.index('</nav>') + 6]
# stop at </footer>: the source page's trailing block (wa-float, to-top,
# main.js) is in our own template, and loading main.js twice attaches the
# FAQ click handler twice, so every open is immediately undone by the second.
FOOT = SRC[SRC.index('<footer class="footer">'):SRC.index('</footer>') + len('</footer>')]
assert 'nav-menu' in NAV and 'disclaimer' in FOOT, "nav/footer lift failed"

WA = "919452181700"
PHONE_D = "+91 94521 81700"
WA_TEXT = "Hi%2C%20mujhe%20FASTag%20me%20help%20chahiye"

# --- the guides -------------------------------------------------------------
# card  = one line used on the hub and in sibling "related" cards
# en/hi = optional cross-links to the matching English service page and the
#         Devanagari page, so a reader who wants the other version can get there
G = [
dict(slug="fastag-kaise-banaye", icon="i-tag",
 title="FASTag Kaise Banaye — Naya Tag Banwane Ka Poora Tarika",
 desc="FASTag kaise banaye? RC aur gaadi number WhatsApp kijiye. Kaun se papers lagte hain, vehicle class kyun sabse zaroori hai, aur kitna time lagta hai — sab yahan.",
 h1="FASTag kaise banaye",
 lead="Do cheezein chahiye — RC ki photo aur gaadi number. Baaki ka kaam hum sambhal lete hain.",
 card="Naya tag banwane ke liye kya kya lagta hai.",
 en=("/services/new-fastag", "New FASTag"), hi=("/hi/naya-fastag", "नया फास्टैग"),
 body="""
            <h2>Kaun se papers lagte hain</h2>
            <ul class="ticks">
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>RC</strong> — aage aur peeche, dono taraf ki photo</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>Gaadi ki photo</strong> — jisme number plate saaf dikhe</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>Owner ka koi ek ID</strong> — Aadhaar, PAN, driving licence ya passport</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>Commercial gaadi</strong> ho to permit aur fitness certificate bhi</li>
            </ul>

            <h2>Sabse badi galti: galat vehicle class</h2>
            <p>FASTag ka rate gaadi ki class se tay hota hai — shahar se nahi, bank se nahi. Private car, jeep aur van class 4 me aati hain; commercial gaadiyan axle ki ginti ke hisaab se class 5 se 16 tak. Agar tag galat class me jaari ho gaya, to jab tak wo tag chalega, <strong>har plaza par galat rate katta rahega</strong>. Isliye hum tag jaari hone se pehle RC se class milate hain — ye ek minute ka kaam saalon ka nuksaan bacha deta hai.</p>

            <h2>Tag kaun deta hai</h2>
            <p>Tag hamesha bank jaari karta hai. Hum ek independent service facilitator hain — kisi ek bank se bandhe nahi hain, isliye aapko wahi tag milta hai jo aapki gaadi aur aapki suvidha ke hisaab se theek ho. Hamara counter Pimpri-Chinchwad me hai, par gaadi Bharat me kahin ki bhi registered ho, kaam ho jata hai.</p>

            <h2>Nayi gaadi par tag pehle se laga ho to</h2>
            <p>Zyadatar nayi gaadiyon par dealer tag laga deta hai, par uski <a href="/help/fastag-kyc-kaise-kare">KYC adhuri</a> chhod deta hai. Gaadi lene ke pehle mahine me hi status check karwa lijiye — warna pehli lambi trip par hi plaza par decline ho jayega, aur tab tak aapko pata bhi nahi hoga ki kaun sa bank hai.</p>
""",
 faq=[
  ("FASTag banwane ke liye kya kya chahiye?",
   "RC ki aage-peeche ki photo, gaadi ki photo jisme number plate saaf dikhe, aur owner ka koi ek ID — Aadhaar, PAN, driving licence ya passport. Commercial gaadi ke liye permit aur fitness certificate bhi lagta hai. Itna WhatsApp par " + PHONE_D + " bhej dijiye."),
  ("Kya FASTag ke liye Aadhaar zaroori hai?",
   "Nahi. ID me se koi ek chalta hai — Aadhaar sabse aasaan padta hai, par PAN, driving licence ya passport bhi kaam karte hain. Kaun sa ID aapke bank ki KYC me aasaani se fit hoga, ye hum pehle dekh lete hain."),
  ("Nayi gaadi par FASTag pehle se laga hota hai?",
   "Haan, zyadatar nayi gaadiyon par dealer tag laga deta hai. Par uski KYC kai baar adhuri reh jaati hai, aur adhuri KYC par bank tag ko hotlist kar deta hai. Gaadi lene ke baad ek baar status check karwa lena chahiye."),
  ("Kya doosri gaadi ka FASTag apni gaadi me laga sakte hain?",
   "Nahi. Tag ek hi registration number par jaari hota hai, aur windscreen se ukhadte hi kaam karna band kar deta hai. Dobara chipkane par hotlist ho jata hai. Nayi gaadi ke liye usi ki RC par naya tag lena padta hai."),
 ]),

dict(slug="fastag-recharge-kaise-kare", icon="i-zap",
 title="FASTag Recharge Kaise Kare — Kisi Bhi Bank Ka Tag",
 desc="FASTag recharge kaise kare? Gaadi number aur amount WhatsApp kijiye. Kitna balance rakhna chahiye, aur recharge ke baad bhi tag na chale to kya karein.",
 h1="FASTag recharge kaise kare",
 lead="Gaadi number aur amount bhejiye. Kaun sa bank hai, ye aapko yaad rakhne ki zaroorat nahi.",
 card="Kitna balance rakhein, aur recharge ke baad bhi tag na chale to kya karein.",
 en=("/services/fastag-recharge", "FASTag recharge"), hi=("/hi/fastag-recharge", "फास्टैग रिचार्ज"),
 body="""
            <h2>Kitna balance rakhna chahiye</h2>
            <p>Itna ki aane-jaane <em>dono</em> taraf ka toll nikal jaye, sirf jaane bhar ka nahi. Ye baat closed expressway par sabse zyada maayne rakhti hai — jaise Agra-Lucknow ya Purvanchal Expressway — jahan poore safar ka paisa nikalte waqt ek saath katta hai. Jo balance khule plaza par nikal jata, wahi expressway ke exit par fail ho sakta hai, aur wahan rukkar baat karne ki jagah bhi nahi hoti.</p>

            <h2>Recharge ho gaya, phir bhi tag nahi chala</h2>
            <p>Teen me se koi ek wajah hoti hai:</p>
            <ul class="ticks">
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> Bank ne amount abhi tag par chadhayi nahi — thodi der lag sakti hai</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> Tag paise ki wajah se nahi, <a href="/help/fastag-kyc-kaise-kare">KYC ki wajah se</a> block hai</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> Recharge kisi doosre gaadi number par chala gaya</li>
            </ul>
            <p>Teenon plaza par ek jaisi hi dikhti hain, par inka ilaaj alag-alag hai. <a href="/help/gaadi-number-se-fastag-kaise-check-kare">Gaadi number bhejiye</a> — asli wajah dekhkar bata denge, andaaze se paise kharch karne ki zaroorat nahi.</p>

            <h2>Toll kat gaya par SMS nahi aaya</h2>
            <p>Aksar iska matlab ye hota hai ki tag ke saath joda hua mobile number purana ho gaya hai. Paisa katta rahega, par aapko pata nahi chalega ki balance kab khatm hone wala hai — aur yahi wo haalat hai jisme log plaza par phanste hain. Number update karana chhota kaam hai, par iska fayda poore saal milta hai.</p>

            <div class="callout"><strong>Hum kabhi bank ka password, OTP ya card ki details nahi maangte.</strong> Recharge ke liye sirf gaadi number aur amount chahiye. Jo koi OTP maange, wo thug hai — chahe wo khud ko bank ka customer care bata raha ho.</div>
""",
 faq=[
  ("Kya ghar baithe FASTag recharge ho sakta hai?",
   "Haan. Gaadi number aur amount WhatsApp par bhejiye — kisi bhi NETC bank ka tag minuton me recharge ho jata hai. Kahin jaane ki zaroorat nahi, aur aapko ye bhi yaad rakhne ki zaroorat nahi ki tag kis bank ka hai."),
  ("Minimum kitna recharge karna padta hai?",
   "Ye bank ke hisaab se alag hota hai, isliye hum koi ek number nahi likhte. Practical salah ye hai: ek poore round trip ka toll rakhiye, sirf ek taraf ka nahi. Closed expressway par to ye zaroori hi hai."),
  ("Recharge ke baad kitni der me balance dikhta hai?",
   "Aam taur par minuton me, par ye bank ki settlement par depend karta hai. Agar turant nahi dikhe to gaadi number bhejiye — hum dekh lenge ki amount tag par chadhi hai ya kahin aur chali gayi."),
  ("Balance khatm hone par plaza par kya hota hai?",
   "Lane me tag decline ho jata hai aur cash dena padta hai. FASTag lane me decline hone wale tag par kai plazas double toll lete hain, isliye balance thoda upar rakhna hi sasta padta hai."),
 ]),

dict(slug="fastag-kyc-kaise-kare", icon="i-id-card",
 title="FASTag KYC Kaise Kare — Ghar Baithe Update",
 desc="FASTag KYC kaise kare? RC aur ek ID WhatsApp kijiye. Balance hone par bhi tag na chale to das me se nau baar wajah KYC hoti hai — yahan poori baat.",
 h1="FASTag KYC kaise kare",
 lead="Balance bhara hone ke baad bhi tag na chale, to das me se nau baar wajah KYC hoti hai.",
 card="Balance hai phir bhi tag band hai? Wajah yahi hoti hai.",
 en=("/services/fastag-kyc-update", "FASTag KYC update"), hi=("/hi/fastag-kyc", "फास्टैग KYC"),
 body="""
            <h2>KYC zaroori kyun hai</h2>
            <p>Tag ke peeche jo wallet hota hai, RBI ke niyam ke mutabiq uski KYC poori honi chahiye. Adhuri ya purani pad chuki KYC par bank tag ko hotlist kar deta hai — aur <strong>hotlisted tag plaza par bilkul khaali tag jaisa hi mana hota hai</strong>. Plaza wala aapko ye nahi bata sakta ki dono me se kaun si baat hai; uske screen par sirf "declined" likha aata hai.</p>

            <h2>Kya kya chahiye</h2>
            <p>Gaadi ki RC aur owner ka koi ek ID — Aadhaar, PAN, driving licence ya passport. Commercial gaadi ke liye permit aur fitness bhi. Bas itna, aur zyadatar banks ye apni app ya portal par online kara lete hain.</p>

            <h2>Nayi gaadi walon ke liye khaas baat</h2>
            <p>Dealer ka lagaya hua tag technically chalu hota hai, par uski KYC kai baar adhuri chhod di jaati hai. Pehle kuch hafte sab theek chalta hai, phir achanak ek lambi trip par tag decline ho jata hai. Agar gaadi nayi hai aur aapne khud KYC nahi karayi, to maan lijiye ki wo pending hai.</p>

            <h2>Jo hum nahi kar sakte</h2>
            <p>Kabhi-kabhi bank ek aisa step maangta hai jo sirf khaata-dhaarak hi kar sakta hai — jaise apni net banking se confirm karna ya video KYC me khud baithna. Aisa ho to hum saaf bata dete hain ki aapko kya karna hai aur kahan karna hai. Adhar me chhod kar paisa nahi lete.</p>
""",
 faq=[
  ("FASTag KYC ke liye kaun se documents lagte hain?",
   "Gaadi ki RC aur owner ka koi ek ID — Aadhaar, PAN, driving licence ya passport. Commercial gaadi ke liye permit aur fitness certificate bhi. Itna WhatsApp par bhej dijiye, aage ka hum dekh lenge."),
  ("KYC adhuri hai to kya hota hai?",
   "Bank tag ko hotlist kar deta hai. Uske baad balance bhara hone par bhi plaza par tag decline hota rahega, aur plaza wala aapko wajah nahi bata sakta. Isliye recharge karte rehne se kuch nahi hota — KYC poori karani padti hai."),
  ("Kya FASTag KYC online ho jaati hai?",
   "Zyadatar banks apni app ya portal par online kara lete hain. Kuch cases me bank video KYC ya branch visit maangta hai — ye bank aur aapke documents par depend karta hai. Hum pehle dekh lete hain ki aapke case me kya lagega."),
  ("Re-KYC kitne saal me karani padti hai?",
   "Iska ek fix jawab nahi hai — ye bank aur customer category par depend karta hai. Jab bank notice bheje ya tag achanak decline hone lage, to turant karwa lena chahiye. Intezaar karne se sirf plaza par dikkat badhti hai."),
 ]),

dict(slug="fastag-balance-kaise-check-kare", icon="i-rupee",
 title="FASTag Balance Kaise Check Kare — Gaadi Number Se",
 desc="FASTag balance kaise check kare? Gaadi number bhejiye. Balance kam hai ya tag hi block hai — plaza par dono ek jaisi dikhti hain, par ilaaj alag hai.",
 h1="FASTag balance kaise check kare",
 lead="Balance kam hai ya tag hi block hai — plaza par dono ek jaisi dikhti hain, par ilaaj alag-alag hai.",
 card="Balance aur status, dono ek saath — bina bank ka naam jaane.",
 en=("/services/fastag-status-check", "FASTag status check"),
 body="""
            <h2>Teen tarike</h2>
            <ul class="ticks">
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>Bank ki app ya portal</strong> — sabse seedha, agar aapko pata hai ki tag kis bank ka hai</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>Toll ka SMS</strong> — har deduction ke baad bacha hua balance usme likha aata hai</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>Humein gaadi number bhejiye</strong> — bank ka naam yaad na ho to ye sabse aasaan hai</li>
            </ul>

            <h2>Balance theek hai par tag decline ho raha hai</h2>
            <p>To dikkat paise ki nahi hai. Do hi baatein bachti hain — <a href="/help/fastag-kyc-kaise-kare">KYC adhuri</a> hai, ya bank ne kisi khaas wajah se tag <a href="/help/fastag-blacklist-kaise-hataye">hotlist</a> kar rakha hai. Dono me balance bhara dikhta hai aur phir bhi lane me "declined" aata hai. Isliye sirf balance dekhna aadha kaam hai; status dekhna poora kaam hai.</p>

            <h2>SMS nahi aa raha</h2>
            <p>Matlab tag ke saath joda hua mobile number purana ho gaya hai. Ye chhoti si cheez lagti hai, par iske bina aapko kabhi pata nahi chalega ki balance khatm hone wala hai. Number update karwa lijiye.</p>

            <div class="callout"><strong>Balance check ke liye humein aapka bank password ya OTP nahi chahiye.</strong> Sirf gaadi number. Koi bhi website ya call jo balance dikhane ke naam par OTP maange, wo fraud hai.</div>
""",
 faq=[
  ("Gaadi number se FASTag balance pata chal sakta hai?",
   "Haan. Registration number ke against tag ka issuer, status aur balance dekha ja sakta hai. Gaadi number WhatsApp par " + PHONE_D + " bhejiye — bank ka naam yaad hona zaroori nahi."),
  ("Kya aapko mera bank ka password chahiye?",
   "Nahi. Hum kabhi bank ka password, OTP ya card ki details nahi maangte, aur aapko bhi kisi ko nahi deni chahiye. Jo maange, wo thug hai — chahe wo khud ko bank ka customer care bata raha ho."),
  ("Balance hone ke baad bhi tag kyun decline ho raha hai?",
   "Aam taur par KYC ya hotlist ki wajah se. Adhuri KYC par bank tag rok deta hai, aur hotlisted tag plaza par khaali tag jaisa hi mana hota hai. Balance dekhne se ye pata nahi chalta — status dekhna padta hai."),
  ("Toll kat gaya par SMS nahi aaya, kya karein?",
   "Tag ke saath joda hua mobile number purana ho sakta hai. Use update karwa lijiye, warna aapko kabhi pehle se pata nahi chalega ki balance khatm hone wala hai."),
 ]),

dict(slug="fastag-blacklist-kaise-hataye", icon="i-shield",
 title="FASTag Block Ya Blacklist? Unblock Aur Hotlist Kaise Hataye",
 desc="FASTag block, blacklist ya hotlist — teenon ka matlab ek hai. Unblock karne ke liye pehle wajah pehchaniye: balance, KYC ya bank ka hotlist. Phir sahi hal.",
 h1="FASTag block ya blacklist? Unblock kaise kare",
 lead="Block, blacklist aur hotlist — teenon ka matlab ek hi hai: bank ne tag par rok laga di hai. Uske peeche teen alag wajah hoti hain, aur sahi wajah pata chale to unblock sasta pad jata hai.",
 card="Teen wajah, teen alag hal. Naya tag lena aksar zaroori nahi hota.",
 en=("/services/fastag-replacement", "Replacement & unblock"), hi=("/hi/fastag-badalna", "टैग बदलवाना"),
 body="""
            <h2>Teen wajah, teen alag hal</h2>
            <ul class="ticks">
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>Balance kam</strong> — <a href="/help/fastag-recharge-kaise-kare">recharge</a> se khul jata hai</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>KYC adhuri ya purani</strong> — <a href="/help/fastag-kyc-kaise-kare">KYC update</a> karani padti hai</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>Bank ka hotlist</strong> kisi khaas wajah se — jaise duplicate tag, dispute ya chori ki report. Ye sirf bank hata sakta hai</li>
            </ul>
            <p>Plaza par teenon ek jaisi dikhti hain. Isliye pehla kadam tag badalna nahi, <a href="/help/fastag-balance-kaise-check-kare">wajah pata karna</a> hai.</p>

            <h2>Recharge ke turant baad nahi khulta — ye normal hai</h2>
            <p>Agar wajah sirf balance thi, to recharge ke baad bank ko hotlist hatane me thoda samay lagta hai. Usi beech me plaza par decline ho sakta hai. Ye koi nayi dikkat nahi hai, bas bank ka update aane me der hai. Lambi trip se pehle recharge kar lena isi liye behtar hai.</p>

            <h2>Naya tag lena aksar zaroori nahi hota</h2>
            <p>Agar wajah balance ya KYC hai, to naya tag kharidna paise ki barbadi hai — aur purana tag phir bhi usi RC par darj rehta hai, jo baad me duplicate ki dikkat bana sakta hai. Tag tab badalna chahiye jab dikkat tag me hi ho: wo toot gaya ho, kinare se ukhad gaya ho, ya balance aur KYC dono theek hone par bhi plaza par padha na ja raha ho.</p>

            <div class="callout"><strong>"Guaranteed blacklist removal" ka dawa karne walon se bachiye.</strong> Hotlist bank hatata hai, koi agent nahi. Hum wajah pata karte hain aur usi hisaab se recharge, KYC ya bank follow-up karate hain — par faisla bank ka hota hai, aur hum jhoothi guarantee nahi dete.</div>
""",
 faq=[
  ("FASTag unblock kaise kare?",
   "Pehle wajah pata kijiye. Balance kam hai to recharge se khul jata hai; KYC adhuri hai to KYC update se; gaadi ki detail mismatch hai to bank record sudharta hai. Gaadi number WhatsApp kijiye — hum status aur wajah dekh kar fix karate hain, aur bank hotlist hata deta hai, aksar usi din."),
  ("Block, blacklist aur hotlist me kya farq hai?",
   "Koi farq nahi — driver 'block' bolte hain, plaza ki screen 'blacklisted' dikhati hai, bank 'hotlist' kehta hai. Teenon ka matlab ek: bank ne tag par rok lagayi hai, isliye koi plaza use nahi leta. Teenon ka hal bhi ek hi hai — wajah hatao, bank rok hata deta hai."),
  ("FASTag blacklist kyun hota hai?",
   "Teen aam wajah hoti hain — balance kam, KYC adhuri ya purani pad chuki, aur bank ka hotlist kisi khaas wajah se jaise duplicate tag ya dispute. Teenon plaza par ek jaisi dikhti hain, par ilaaj alag-alag hai."),
  ("Recharge karne par blacklist hat jata hai?",
   "Agar wajah sirf balance thi to haan, par bank ka update aane me thoda samay lag sakta hai. Usi beech plaza par decline ho sakta hai. Agar wajah KYC ya hotlist hai, to recharge se kuch nahi hoga."),
  ("Kya aap blacklist hata sakte hain?",
   "Hum wajah pata karte hain aur usi hisaab se recharge, KYC update ya bank ke saath follow-up karate hain. Hotlist bank hatata hai, hum nahi — aur jo koi guaranteed blacklist removal ka dawa kare, usse bachiye."),
  ("Blacklisted tag par plaza par kya hota hai?",
   "Lane me tag decline ho jata hai aur cash dena padta hai. Kai plazas FASTag lane me invalid tag par double toll lete hain, isliye lambi trip se pehle status check karwa lena sasta padta hai."),
 ]),

dict(slug="gaadi-number-se-fastag-kaise-check-kare", icon="i-search",
 title="Gaadi Number Se FASTag Kaise Check Kare",
 desc="Gaadi number se FASTag kaise check kare — tag kis bank ka hai, chalu hai ya hotlisted, aur balance kitna. Purani gaadi khareedne se pehle ye zaroor dekhiye.",
 h1="Gaadi number se FASTag kaise check kare",
 lead="Tag kis bank ka hai, chalu hai ya nahi, aur balance kitna — sab gaadi number se pata chal jata hai.",
 card="Bank ka naam yaad nahi? Sirf registration number se kaam ho jata hai.",
 en=("/services/fastag-status-check", "FASTag status check"),
 body="""
            <h2>Kya kya pata chal jata hai</h2>
            <ul class="ticks">
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> Tag kis bank ne jaari kiya hai</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> Tag active hai, hotlisted hai, ya band pada hai</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> Balance kitna bacha hai</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> Usi registration par ek se zyada tag darj hain ya nahi</li>
            </ul>
            <p>Yahi wajah hai ki hum pehla kadam yahi rakhte hain. Bina wajah jaane recharge karna ya naya tag lena — dono me paisa jata hai aur dikkat wahin rehti hai.</p>

            <h2>Purani gaadi khareed rahe hain to ye zaroor karwayein</h2>
            <p>Pichhle owner ka tag gaadi par laga reh jana aam baat hai. Uske baad do dikkat aati hain: ek, uska toll uske account se katta rehta hai aur wo dispute kar sakta hai; do, aap apne naam par naya tag lete hain to usi RC par do tag ho jate hain, jo hotlisting ki wajah ban jata hai. Khareedne se pehle status dekh lena das minute ka kaam hai.</p>
            <p>Ek baat saaf: hum aapko registration ke against tag ka <em>status</em> bata sakte hain — <strong>pichhle owner ki personal details nahi dete</strong>. Wo hamari jaankari nahi hai aur dena theek bhi nahi hoga.</p>

            <h2>Ek gaadi par do tag nahi chalte</h2>
            <p>NETC system ek registration number par ek active tag hi maanta hai. Purana tag band karaye bina naya lagwane se banks duplicate dekhte hain aur aksar naya tag hi hotlist ho jata hai. <a href="/help/fastag-band-kaise-kare">Purana tag pehle band karwana</a> hi sahi tareeka hai.</p>
""",
 faq=[
  ("Kya kisi bhi gaadi ka FASTag check kiya ja sakta hai?",
   "Registration number ke against tag ka status dekha ja sakta hai — jaise tag active hai ya hotlisted. Hum pichhle ya kisi doosre owner ki personal details nahi dete; wo na hamari jaankari hai, na dena theek hoga."),
  ("Mujhe nahi pata mera tag kis bank ka hai, kya karein?",
   "Koi dikkat nahi. Gaadi number bhejiye — issuer bank hum dekh lenge. Zyadatar logon ko ye yaad nahi hota, khaas taur par jab tag dealer ne lagaya ho."),
  ("Ek gaadi par do FASTag ho sakte hain?",
   "Nahi. Ek registration par ek hi active tag chalta hai. Do tag darj hone par banks aksar naye tag ko hi hotlist kar dete hain. Naya lene se pehle purana band karwana chahiye."),
  ("Gaadi bech di, tag ka kya karein?",
   "Use band karwana chahiye, warna naye owner ka toll aapke account se katta rahega. Poora tareeka FASTag band kaise kare wale page par likha hai."),
 ]),

dict(slug="fastag-band-kaise-kare", icon="i-alert",
 title="FASTag Band Kaise Kare — Close Aur Surrender",
 desc="Gaadi bech di ya scrap kara di? FASTag band kaise kare, kaun se papers lagte hain, aur band na karne par kya nuksaan hota hai — seedhi baat.",
 h1="FASTag band kaise kare",
 lead="Gaadi bech di ya scrap kara di? Tag apne naam par chhod dena mehnga pad sakta hai.",
 card="Gaadi bechne, scrap karane ya tag kho jaane ke baad ka sahi kadam.",
 body="""
            <h2>Tag band karna kab zaroori hai</h2>
            <ul class="ticks">
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> Gaadi bech di — sabse aam wajah</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> Gaadi scrap karwa di ya permanently band kar di</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> Tag kho gaya ya chori ho gaya</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> Insurance total loss ke baad gaadi aapke paas nahi hai</li>
            </ul>

            <h2>Band na karein to kya hota hai</h2>
            <p>Tag aapke naam aur aapke account se juda rehta hai. Matlab <strong>naye owner ka toll aapke paise se katta rahega</strong>, aur agar us gaadi par koi dispute bane to usme aapka naam aayega. Log mahino baad notice dekhkar hairaan hote hain. Ye wo kaam hai jo log sabse zyada taalte hain aur jiska nuksaan sabse chup-chaap hota hai.</p>

            <h2>Kaise hota hai</h2>
            <p>Close sirf jaari karne wala bank karta hai. Aam taur par RC transfer ka proof ya sale papers maange jate hain, aur request usi account se aani chahiye jisse tag juda hai. Hum ye dekh kar bata dete hain ki tag kis bank ka hai aur us bank ko kya chahiye — chakkar lagane se pehle hi.</p>

            <h2>Deposit aur bacha hua balance</h2>
            <p>Security deposit aur bacha hua balance bank apne niyam ke hisaab se wapas karta hai, aur ye har bank me alag hota hai. Hum koi amount ya timeline guarantee nahi karte — <a href="/help/fastag-ka-paisa-wapas-kaise-milega">is page par</a> poori baat likhi hai.</p>
""",
 faq=[
  ("Gaadi bechne ke baad FASTag ka kya karein?",
   "Use jaari karne wale bank se close karwana chahiye. Band na karne par naye owner ka toll aapke account se katta rahega, aur dispute hone par aapka naam aayega. Gaadi number bhejiye — hum bata denge kis bank ka hai aur kya lagega."),
  ("Kya FASTag doosri gaadi me transfer ho sakta hai?",
   "Nahi. Tag ek hi registration number par jaari hota hai aur windscreen se ukhadte hi kaam karna band kar deta hai. Nayi gaadi ke liye usi ki RC par naya tag lena padta hai."),
  ("FASTag band karne par paisa wapas milta hai?",
   "Security deposit aur bacha hua balance bank apne niyam ke hisaab se wapas karta hai. Rakam aur samay har bank me alag hota hai, isliye hum koi guarantee nahi dete."),
  ("Tag kho gaya ya chori ho gaya to?",
   "Bank ko turant batwaiye taki tag rok diya jaye, warna uspar toll katta rah sakta hai. Uske baad usi RC par naya tag jaari karaya jata hai."),
 ]),

dict(slug="e-challan-kaise-check-kare", icon="i-receipt",
 title="E-Challan Kaise Check Kare — Gaadi Number Se",
 desc="E-challan kaise check kare? Gaadi number bhejiye — kaun sa challan, kab ka aur kahan ka, sab pata chal jata hai. Challan maaf karane ka dawa jhooth hai.",
 h1="E-challan kaise check kare",
 lead="Gaadi number bhejiye — kaun sa challan, kab ka, aur kahan ka, sab bata denge.",
 card="Kitne challan baki hain, aur kaun kya nahi kar sakta.",
 en=("/services/e-challan", "E-challan check"), hi=("/hi/e-challan", "ई-चालान"),
 body="""
            <div class="callout"><strong>Challan maaf karane ka dawa jhooth hai.</strong> E-challan ya to bhara jata hai, ya sambandhit authority ya adalat me challenge kiya jata hai. Hum challan dekh sakte hain aur samjha sakte hain — <strong>radd nahi kara sakte, aur na koi aur kara sakta hai</strong>. Jo paise lekar ye dawa kare, wo thug hai.</div>

            <h2>Challan chhod dene se kya hota hai</h2>
            <p>Wo apne aap khatm nahi hota. Bakaya challan gaadi ki fitness aur registration ke kaamon me adanga daalte hain, gaadi bechte waqt saamne aate hain, aur kai rajyon me adalat ka notice tak aa jata hai. Samay rehte dekh lena sasta padta hai — baad me yahi kaam bade kharche me badal jata hai.</p>

            <h2>Toll katna aur challan ek cheez nahi hai</h2>
            <p>FASTag se jo paisa katta hai, wo sadak istemaal karne ki fees hai. E-challan traffic ya transport department ka jurmaana hai. <strong>Dono alag system hain</strong>, aur toll katne se kabhi challan nahi banta. Log aksar SMS dekhkar ulat samajh lete hain — isliye ye saaf kar dena zaroori hai.</p>

            <h2>Hum kya karte hain</h2>
            <p>Gaadi number se jo challan darj hain, wo dekh kar bata dete hain — kis din ka, kis jagah ka, aur kis dhaara me. Uske baad faisla aapka: bharna hai ya challenge karna hai. Hum bas ye pakka kar dete hain ki aapko andhere me faisla na karna pade.</p>
""",
 faq=[
  ("Kya aap e-challan maaf kara sakte hain?",
   "Nahi, aur koi nahi kara sakta. Challan ya to bhara jata hai ya sambandhit authority ya adalat me challenge kiya jata hai. Hum challan dekh sakte hain aur samjha sakte hain, bas. Jo paise lekar maaf karane ka dawa kare, usse bachiye."),
  ("Gaadi number se challan kaise pata kare?",
   "Gaadi number WhatsApp par " + PHONE_D + " bhejiye. Jo challan us registration par darj hain, hum bata denge — kis din ka, kahan ka aur kis dhaara me."),
  ("Purana challan khud khatm ho jata hai?",
   "Nahi. Bakaya challan gaadi ki fitness aur registration ke kaamon me adanga daalte hain, bechte waqt saamne aate hain, aur kai rajyon me adalat ka notice bhi aata hai."),
  ("FASTag se challan ka paisa katta hai?",
   "Nahi. FASTag se sirf toll katta hai. E-challan traffic ya transport department ka jurmaana hai aur wo poori tarah alag system hai. Toll katne se challan nahi banta."),
 ]),

dict(slug="fastag-kitne-din-me-aata-hai", icon="i-clock",
 title="FASTag Kitne Din Me Aata Hai — Aur Kya Time Khata Hai",
 desc="FASTag kitne din me aata hai? Papers poore hon to zyadatar mamlon me usi din. Jo cheezein time khati hain aur jaldi karane ka tarika — yahan padhiye.",
 h1="FASTag kitne din me aata hai",
 lead="Papers poore hon to zyadatar mamlon me usi din. Jo cheezein time kha jaati hain, wo neeche likhi hain.",
 card="Same day kab ho jata hai, aur kaun si cheez atka deti hai.",
 body="""
            <h2>Kya cheez time kha jaati hai</h2>
            <ul class="ticks">
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> RC ki photo adhuri ya dhundhli — sirf ek taraf ki photo kaafi nahi hoti</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> Number plate photo me saaf na dikhna</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> Commercial gaadi ke permit ya fitness ka na hona</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <a href="/help/fastag-kaise-banaye">Vehicle class</a> me confusion — jaise tempo traveller ko car maan lena</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> Bank ka koi KYC step jo sirf khaata-dhaarak khud kar sakta hai</li>
            </ul>

            <h2>Jaldi karane ka tarika</h2>
            <p>Saare papers ek hi message me bhejiye, alag-alag nahi. Photo din ki roshni me, poori RC frame me. Commercial gaadi ho to permit aur fitness pehle se taiyaar rakhiye. Zyadatar deri isi baat me hoti hai ki ek document peeche reh jata hai aur poora kaam uske intezaar me ruka rehta hai.</p>

            <h2>Tag aane ke baad</h2>
            <p>Tag windscreen par sahi jagah chipakna chahiye — andar ki taraf, rear-view mirror ke paas, bina kisi metallic film ke peeche. Ek baar chipakne ke baad <strong>ukhadne par wo dobara kaam nahi karta</strong>; ye jaanbujhkar aisa banaya gaya hai taaki ek tag kai gaadiyon me na ghumaya ja sake. Isliye pehli baar me hi theek jagah lagaiye.</p>

            <div class="callout"><strong>Hum same-day ki jhoothi guarantee nahi dete.</strong> Zyadatar mamlon me usi din ho jata hai, par aakhir me tag bank jaari karta hai aur uska process bank ke haath me hai. Agar aapke case me zyada samay lagne wala hai, hum pehle bata dete hain — baad me bahana nahi banate.</div>
""",
 faq=[
  ("FASTag kitne time me ban jata hai?",
   "Papers poore aur saaf hon to zyadatar mamlon me usi din. Deri aam taur par documents me hoti hai — adhuri RC photo, number plate saaf na dikhna, ya commercial gaadi ke permit aur fitness ka na hona."),
  ("Same day FASTag mil sakta hai?",
   "Zyadatar mamlon me haan, par ye bank ke process par depend karta hai aur hum jhoothi guarantee nahi dete. Agar aapke case me zyada samay lagne wala hai to hum pehle hi bata dete hain."),
  ("Tag aane ke baad kitni der me chalu hota hai?",
   "Jaari hone ke baad tag chalu hota hai, par pehli trip se pehle balance aur KYC dono check kar lena chahiye. Adhuri KYC par tag jaari hone ke baad bhi plaza par decline ho sakta hai."),
  ("Tag windscreen par kahan lagana chahiye?",
   "Andar ki taraf, rear-view mirror ke paas, aur kisi metallic ya heat-reflective film ke peeche nahi. Ek baar chipakne ke baad ukhadne par tag dobara kaam nahi karta, isliye pehli baar me hi sahi jagah lagaiye."),
 ]),

dict(slug="fastag-annual-pass-kaise-banaye", icon="i-ticket",
 title="FASTag Annual Pass Kaise Banaye — ₹3,000 Ka Pass",
 desc="₹3,000 ka FASTag annual pass kaise banaye — ek saal ya 200 trip, jo pehle poora ho. Ye sirf private car, jeep aur van ke liye hai, taxi ya bus ke liye nahi.",
 h1="FASTag annual pass kaise banaye",
 lead="₹3,000 ka NHAI annual pass — ek saal ya 200 trip, jo pehle poora ho. Par ye sirf private car, jeep aur van ke liye hai.",
 card="₹3,000 ka pass kiske liye hai, kahan chalta hai, aur kiske liye nahi.",
 en=("/services/fastag-annual-pass", "FASTag annual pass"),
 body="""
            <h2>Kiske liye hai aur kiske liye nahi</h2>
            <p>Ye pass <strong>sirf private, non-commercial car, jeep aur van</strong> ke liye hai. Commercial taxi, bus, tempo traveller aur maal gaadi isme nahi aati — chahe wo dikhne me car jaisi hi ho. Jo koi taxi ke liye ye pass bech raha ho, samajh lijiye baat sahi nahi hai, aur paisa doob sakta hai.</p>

            <h2>Kahan chalta hai</h2>
            <p>NHAI ke national highway plazas par. <strong>State highway aur private ya concessionaire plazas par ye nahi chalta.</strong> Iska sabse aam udaharan Mumbai-Pune Expressway hai — wo NHAI ka plaza nahi hai, isliye wahan toll aapke tag ke balance se hi katega, pass hone par bhi. Apne rozmarra ke raaste dekh lijiye ki wo NHAI ke hain ya nahi.</p>

            <h2>Faida kab hai</h2>
            <p>Seedhi baat: faida isi par tika hai ki saal me aap NHAI plazas se kitni baar nikalte hain. Rozana highway par chalne walon ke liye ye aksar sasta padta hai; mahine me ek-do baar nikalne walon ke liye nahi. Andaaza lagane ki zaroorat nahi — <a href="/tools/fastag-annual-pass-calculator">pass calculator</a> me apne trips daal kar dekh lijiye.</p>

            <h2>Kaise banta hai</h2>
            <p>Pass aapke usi FASTag par activate hota hai, naya tag nahi lagta. Shart ek hi hai — tag chalu ho aur uski <a href="/help/fastag-kyc-kaise-kare">KYC poori</a> ho. Ek saal ya 200 trip, jo pehle poora ho jaye, uske baad pass khatm ho jata hai aur toll normal tareeke se balance se katne lagta hai.</p>
""",
 faq=[
  ("₹3,000 wala annual pass kiske liye hai?",
   "Sirf private, non-commercial car, jeep aur van ke liye. Ye NHAI ke national highway plazas par ek saal ya 200 trip, jo pehle poora ho, tak chalta hai. Commercial taxi, bus aur maal gaadi isme nahi aati."),
  ("Kya taxi par annual pass chalta hai?",
   "Nahi. Commercial registration wali gaadiyan is pass me shamil nahi hain, chahe wo dikhne me private car jaisi hi ho. Jo koi taxi ke liye ye pass bech raha ho, usse bachiye."),
  ("Mumbai-Pune Expressway par pass chalta hai?",
   "Nahi. Wo NHAI ka plaza nahi hai, isliye wahan toll aapke tag ke balance se hi katega. Pass sirf NHAI ke national highway plazas par chalta hai."),
  ("Pass khatm hone ke baad kya hota hai?",
   "Ek saal ya 200 trip, jo pehle poora ho, uske baad pass khatm ho jata hai aur toll normal tareeke se tag ke balance se katne lagta hai. Isliye balance phir se dekhna shuru kar dijiye."),
 ]),

dict(slug="fastag-kis-bank-ka-sabse-accha-hai", icon="i-bank",
 title="FASTag Kis Bank Ka Sabse Accha Hai — Seedha Sach",
 desc="FASTag kis bank ka sabse accha hai? Toll plaza par koi fark nahi padta — har NETC tag ek jaisa padha jata hai. Fark sirf recharge aur KYC ki aasani me hai.",
 h1="FASTag kis bank ka sabse accha hai",
 lead="Toll plaza par koi fark nahi padta. Fark sirf isme hai ki recharge aur KYC aapke liye kitna aasaan rahega.",
 card="Seedha sach: plaza par sab tag barabar hain. Fark kahan hai.",
 body="""
            <h2>Plaza par sab tag barabar hain</h2>
            <p>Har NETC tag har NETC lane me ek jaisa hi padha jata hai. Reader ko ye nahi pata hota ki tag kis bank ka hai, aur toll ka rate gaadi ki class aur plaza se tay hota hai — bank se nahi. <strong>Jo page kahe ki falan bank ka tag sadak par "tez" chalta hai, wo aapko kuch bech raha hai.</strong></p>

            <h2>To phir fark kya hai</h2>
            <ul class="ticks">
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>Recharge ka tarika</strong> — jis bank me pehle se account hai, usme top-up sabse aasaan padta hai</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>App kaisi hai</strong> — balance dekhna aur statement nikalna kitna aasaan hai</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>KYC me kaun se papers fit hote hain</strong> — commercial gaadi walon ke liye ye bada fark banta hai</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>Fleet ke liye bulk recharge</strong> — kai gaadiyan hon to ye sabse zaroori baat hai</li>
            </ul>

            <h2>Kaise chuniye</h2>
            <p>Ek gaadi ho to seedhi salah: jis bank me aapka account pehle se hai. Recharge ki aadat usi se banegi aur KYC me bhi kam dikkat aayegi. Kai gaadiyan hon to hum ek hi jagah se saari tags sambhalte hain, taaki har mahine alag-alag app me na ghoomna pade. Har bank ki poori jaankari <a href="/banks/">bank wise page</a> par likhi hai.</p>

            <div class="callout"><strong>Hum kisi ek bank se bandhe nahi hain.</strong> Har NETC bank ke tag par kaam karte hain, isliye humein aapko koi khaas bank bechne ki zaroorat nahi — aur hum bechte bhi nahi. Hum kisi bank ka customer care number bhi nahi chhapte: number badalte rehte hain, aur thug nakli helpline daalkar OTP nikalte hain. Number hamesha apne bank ki app ya passbook se lijiye.</div>
""",
 faq=[
  ("Kaun se bank ka FASTag sabse accha hai?",
   "Toll plaza par koi fark nahi padta — har NETC tag har lane me ek jaisa padha jata hai. Fark sirf isme hai ki recharge aur KYC aapke liye kitna aasaan rahega. Seedhi salah: jis bank me aapka account pehle se hai."),
  ("Kya bank badalne se toll kam katega?",
   "Nahi. Toll ka rate gaadi ki class aur plaza se tay hota hai, bank se nahi. Jo koi kahe ki unke bank ka tag sasta padta hai, wo galat keh raha hai."),
  ("Kya ek bank se doosre bank me FASTag transfer ho sakta hai?",
   "Nahi. Purana tag band karake naye bank se naya tag lena padta hai. Purana band na karne par usi RC par do tag ho jate hain, jo hotlisting ki wajah ban jata hai."),
  ("Aap kis bank ka tag dete hain?",
   "Hum har NETC bank par kaam karte hain aur kisi ek se bandhe nahi hain. Aapki gaadi, aapke papers aur aapki suvidha dekhkar bata dete hain ki kaun sa theek rahega."),
 ]),

dict(slug="fastag-ka-paisa-wapas-kaise-milega", icon="i-refresh",
 title="FASTag Ka Paisa Wapas Kaise Milega — Deposit Aur Galat Toll",
 desc="FASTag ka security deposit, bacha hua balance aur galat kata hua toll — kaun sa paisa wapas milta hai aur kaise. Bina jhoothi guarantee, seedhi baat.",
 h1="FASTag ka paisa wapas kaise milega",
 lead="Tag ke peeche do tarah ka paisa hota hai — security deposit aur aapka balance. Dono ka rule alag hai.",
 card="Deposit, bacha hua balance aur galat toll — kya wapas milta hai.",
 body="""
            <h2>Security deposit</h2>
            <p>Tag jaari karte waqt bank ek security deposit rakhta hai. Ye <strong>har bank me alag hota hai</strong>, isliye hum koi ek rakam nahi likhte — jo page koi fix number likhe, wo andaaza hai. Tag close karate waqt bank apne niyam ke hisaab se deposit ka hisaab karta hai. Rakam aur samay bank tay karta hai, hum nahi.</p>

            <h2>Bacha hua balance</h2>
            <p>Tag band karane ki prakriya me bacha hua balance bank wapas karta hai, aam taur par usi account me jisse tag juda hai. Isliye <a href="/help/fastag-band-kaise-kare">tag theek tareeke se band karana</a> zaroori hai — tag ko bas chhod dene se balance kahin nahi jata, aur toll katta reh sakta hai.</p>

            <h2>Galat toll kat gaya</h2>
            <p>Aisa hota hai — ek hi trip par do baar kat jana, ya un plaza ka paisa katna jahan se aap nikle hi nahi. Iska raasta bank ya NETC ke through dispute raise karna hai, aur usme plaza, date aur time chahiye hota hai. Hum dispute raise karane me madad kar sakte hain, par <strong>faisla bank aur NETC ka hota hai</strong>. Jitni jaldi raise karein, utna behtar — purane transaction par baat karna mushkil ho jata hai.</p>

            <div class="callout"><strong>Hum refund ki ya timeline ki guarantee nahi dete.</strong> Deposit, balance aur dispute — teenon par faisla bank ka hai. Hum sirf ye pakka karte hain ki request sahi jagah, sahi papers ke saath jaye, aur aapko pata ho ki kya ummeed rakhni hai. Jo koi "guaranteed refund" ka dawa kare, usse bachiye.</div>
""",
 faq=[
  ("FASTag ka security deposit wapas milta hai?",
   "Tag close karate waqt bank apne niyam ke hisaab se deposit ka hisaab karta hai. Rakam har bank me alag hoti hai, isliye hum koi fix number ya timeline nahi batate — faisla bank ka hota hai."),
  ("Galat toll kat gaya, paisa wapas milega?",
   "Iska raasta bank ya NETC ke through dispute raise karna hai, aur usme plaza, date aur time chahiye. Hum raise karane me madad kar sakte hain, par faisla bank aur NETC ka hota hai. Jitni jaldi raise karein, utna behtar."),
  ("Ek hi plaza par do baar kat gaya to?",
   "Ye duplicate deduction ka aam case hai aur isi dispute process me jata hai. SMS ya statement ki jaankari — plaza ka naam, date aur time — rakh lijiye, usse baat aasaan ho jati hai."),
  ("Tag band karne par bacha hua balance ka kya hota hai?",
   "Band karne ki prakriya me bank bacha hua balance wapas karta hai, aam taur par usi account me jisse tag juda hai. Isliye tag ko bas chhod dena nahi chahiye — theek tareeke se close karwana chahiye."),
 ]),
]

BY = {g["slug"]: g for g in G}

# --- template ---------------------------------------------------------------
# Token replacement rather than str.format(), so nothing in the body or the GA4
# snippet needs brace escaping.
TPL = """<!DOCTYPE html>
<html lang="hi-Latn">
<head>
    <meta charset="UTF-8">
    <script>document.documentElement.className+=" js";</script>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>@TITLE@</title>
    <meta name="description" content="@DESC@">
    <meta name="robots" content="index, follow, max-image-preview:large">
    <meta name="theme-color" content="#10202B">
    <link rel="canonical" href="https://fasttagservice.in@URL@">
    <meta property="og:type" content="article">
    <meta property="og:title" content="@TITLE@">
    <meta property="og:description" content="@DESC@">
    <meta property="og:image" content="https://fasttagservice.in/assets/og/@OG@">
    <meta property="og:image:width" content="1200">
    <meta property="og:image:height" content="630">
    <meta property="og:url" content="https://fasttagservice.in@URL@">
    <meta property="og:site_name" content="FASTag Service">
    <meta property="og:locale" content="hi_IN">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="@TITLE@">
    <meta name="twitter:description" content="@DESC@">
    <meta name="twitter:image" content="https://fasttagservice.in/assets/og/@OG@">
    <link rel="icon" href="/favicon.ico" sizes="32x32">
    <link rel="icon" type="image/svg+xml" href="/assets/images/logo.svg">
    <link rel="apple-touch-icon" href="/assets/images/apple-touch-icon.png">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&amp;family=Noto+Sans+Devanagari:wght@400;600;700&amp;display=swap">
    <link rel="stylesheet" href="/assets/css/style.css">
    <link rel="stylesheet" href="/assets/css/subpage.css">
    <script type="application/ld+json">
    @BREADCRUMB@
    </script>
@FAQLD@    <!-- Google Analytics 4 -->
    <script async src="https://www.googletagmanager.com/gtag/js?id=G-8Y0YVRBM8Q"></script>
    <script>
      window.dataLayer = window.dataLayer || [];
      function gtag(){dataLayer.push(arguments);}
      gtag('js', new Date());
      gtag('config', 'G-8Y0YVRBM8Q');
    </script>
</head>
<body>

@NAV@

<header class="subhero">
    <div class="container">
        <div class="crumb"><a href="/">Home</a> / <a href="/help/">Hindi help</a>@CRUMBTAIL@</div>
        <h1>@H1@</h1>
        <p>@LEAD@</p>
        <div class="hero-ctas">
            <a href="https://wa.me/@WA@?text=@WATEXT@" class="btn btn-wa"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-whatsapp"/></svg> WhatsApp kijiye</a>
            <a href="tel:+@WA@" class="btn btn-ghost"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-phone"/></svg> @PHONE@</a>
        </div>
    </div>
</header>

<section class="section">
    <div class="container">
        <div class="prose" style="max-width:820px;margin:0 auto">
@BODY@
@XLINKS@        </div>
    </div>
</section>
@FAQ@@RELATED@
@FOOT@
<div class="mbar" aria-label="Quick contact">
  <a class="btn btn-ghost" href="tel:+919452181700"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-phone"/></svg> Call</a>
  <a class="btn btn-wa" href="https://wa.me/@WA@?text=@WATEXT@" target="_blank" rel="noopener"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-whatsapp"/></svg> WhatsApp</a>
</div>
<script src="/assets/js/main.js"></script>
</body>
</html>
"""


def faq_bits(qa, heading):
    items = "\n".join(
        '                <div class="faq-item">\n'
        '                    <button class="faq-q" type="button">' + html.escape(q) +
        '<svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-chevron-down"/></svg></button>\n'
        '                    <div class="faq-a"><p>' + html.escape(a) + '</p></div>\n'
        '                </div>' for q, a in qa)
    sec = ('\n<section class="section" id="faq" style="background:var(--bg-2)">\n    <div class="container">\n'
           '        <div class="section-head center"><span class="eyebrow">Sawal-jawab</span>'
           '<h2 class="section-title">' + html.escape(heading) + '</h2></div>\n'
           '        <div class="faq-list" style="max-width:820px;margin:0 auto">\n'
           + items + '\n        </div>\n    </div>\n</section>\n')
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": "hi-Latn-IN",
          "mainEntity": [{"@type": "Question", "name": q,
                          "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}
    return sec, ('    <script type="application/ld+json">\n    '
                 + json.dumps(ld, ensure_ascii=False) + '\n    </script>\n')


def rcard(g):
    return ('<div class="rcard"><div class="ic"><svg class="svgi" aria-hidden="true">'
            '<use href="/assets/icons.svg#%s"/></svg></div><h3>%s</h3><p>%s</p>'
            '<a href="/help/%s">Padhiye <svg class="svgi" aria-hidden="true">'
            '<use href="/assets/icons.svg#i-arrow-right"/></svg></a></div>'
            % (g["icon"], html.escape(g["h1"]), html.escape(g["card"]), g["slug"]))


def render(url, title, desc, h1, lead, body, crumb_tail, faq_sec, faq_ld, bc, og, xlinks, related):
    out = TPL
    for k, v in (("@TITLE@", html.escape(title)), ("@DESC@", html.escape(desc)),
                 ("@URL@", url), ("@OG@", og), ("@BREADCRUMB@", bc), ("@FAQLD@", faq_ld),
                 ("@NAV@", NAV), ("@CRUMBTAIL@", crumb_tail), ("@H1@", html.escape(h1)),
                 ("@LEAD@", html.escape(lead)), ("@BODY@", body), ("@XLINKS@", xlinks),
                 ("@FAQ@", faq_sec), ("@RELATED@", related), ("@FOOT@", FOOT),
                 ("@WA@", WA), ("@WATEXT@", WA_TEXT), ("@PHONE@", PHONE_D)):
        out = out.replace(k, v)
    assert "@" not in re.sub(r'(href|src)="[^"]*"|@context|@type|@id|@graph', '', out), "unreplaced token"
    return out


d = pathlib.Path("help")
d.mkdir(exist_ok=True)

for i, g in enumerate(G):
    url = "/help/" + g["slug"]
    sec, ld = faq_bits(g["faq"], g["h1"] + " — aksar poochhe jaane wale sawal")
    bc = json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://fasttagservice.in/"},
        {"@type": "ListItem", "position": 2, "name": "Hindi help", "item": "https://fasttagservice.in/help/"},
        {"@type": "ListItem", "position": 3, "name": g["h1"], "item": "https://fasttagservice.in" + url}]},
        ensure_ascii=False)

    # cross-links to the English and Devanagari versions of the same subject
    bits = []
    if g.get("en"):
        bits.append('Full English version: <a href="%s">%s</a>' % g["en"])
    if g.get("hi"):
        bits.append('देवनागरी में: <a href="%s">%s</a>' % g["hi"])
    xl = ('            <p class="fineprint" style="margin-top:28px">' + ' &nbsp;·&nbsp; '.join(bits)
          + '</p>\n') if bits else ""

    sibs = [G[(i + k) % len(G)] for k in (1, 2, 3)]
    rel = ('\n<section class="section">\n    <div class="container">\n'
           '        <div class="section-head center"><span class="eyebrow">Aage padhiye</span>'
           '<h2 class="section-title">Ye sawal bhi log poochte hain</h2></div>\n'
           '        <div class="related">\n            '
           + '\n            '.join(rcard(s) for s in sibs)
           + '\n        </div>\n    </div>\n</section>\n')

    (d / (g["slug"] + ".html")).write_text(render(
        url, g["title"], g["desc"], g["h1"], g["lead"], g["body"],
        " / " + html.escape(g["h1"]), sec, ld, bc, "help-" + g["slug"] + ".png", xl, rel))

# --- hub --------------------------------------------------------------------
cards = "\n            ".join(
    '<a class="svc" href="/help/%s" style="text-decoration:none"><div class="ic">'
    '<svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#%s"/></svg></div>'
    '<h3>%s</h3><p>%s</p><span class="more">Padhiye <svg class="svgi" aria-hidden="true">'
    '<use href="/assets/icons.svg#i-arrow-right"/></svg></span></a>'
    % (g["slug"], g["icon"], html.escape(g["h1"]), html.escape(g["card"])) for g in G)

HUB_BODY = """
            <h2>Ye pages kis liye hain</h2>
            <p>Hum roz jo sawal sunte hain, wo zyadatar Hindi me hote hain — bas Roman me likhe hue. "FASTag kaise banaye", "recharge kiya phir bhi tag nahi chala", "blacklist kaise hataye". Yahan unka chhota aur saaf jawab hai, usi bhasha me jisme log poochte hain.</p>
            <p>Har page ek hi sawal par hai. Jo baat hum nahi kar sakte, wo bhi saaf likhi hai — kyunki is kaam me aadha nuksaan jhoothe waade se hi hota hai.</p>
            <div class="callout"><strong>Teen baatein pehle hi saaf kar dete hain.</strong> Ek, hum NHAI, IHMCL, NPCI ya koi bank nahi hain — tag hamesha bank jaari karta hai. Do, <a href="/help/e-challan-kaise-check-kare">koi bhi e-challan maaf nahi kara sakta</a>. Teen, hum kabhi bank password, OTP ya card details nahi maangte, aur kisi bank ka customer care number bhi nahi chhapte — thug nakli helpline daalkar OTP nikalte hain, isliye number hamesha apne bank ki app ya passbook se lijiye.</div>
"""

HUB_TAIL = """
<section class="section" style="background:var(--bg-2)">
    <div class="container">
        <div class="section-head center"><span class="eyebrow">Sab sawal</span><h2 class="section-title">FASTag ke sawal, Hindi me</h2></div>
        <div class="services-grid">
            @CARDS@
        </div>
    </div>
</section>
"""

HUB_FAQ = [
 ("FASTag kaise banaye?",
  "RC ki photo aur gaadi number WhatsApp par " + PHONE_D + " bhej dijiye. Hum gaadi ki sahi class pakki karke tag jaari karate hain. Zyadatar mamlon me usi din ho jata hai."),
 ("Balance hone ke baad bhi tag kyun nahi chal raha?",
  "Aam taur par KYC ki wajah se. Adhuri ya purani KYC par bank tag hotlist kar deta hai, aur plaza par wo bilkul khaali tag jaisa hi mana hota hai. Gaadi number bhejiye, hum asli wajah dekhkar bata denge."),
 ("Kya aap e-challan maaf kara sakte hain?",
  "Nahi, aur koi nahi kara sakta. Challan ya to bhara jata hai ya adalat me challenge kiya jata hai. Hum challan dekh sakte hain aur samjha sakte hain, bas."),
 ("Kaun se bank ka FASTag sabse accha hai?",
  "Toll plaza par koi fark nahi padta — har NETC tag ek jaisa padha jata hai. Fark sirf recharge aur KYC ki aasani me hai. Jis bank me aapka account pehle se hai, wahi sabse aasaan padta hai."),
 ("Kya aapko bank ka OTP ya password chahiye hota hai?",
  "Kabhi nahi. Humein sirf gaadi number aur jo kaam karana hai, uski jaankari chahiye. Jo koi OTP, password ya card ki details maange, wo thug hai — chahe wo khud ko bank ka customer care bataye."),
 ("Kya ye sirf Hindi bolne walon ke liye hai?",
  "Nahi. Yahi jaankari English me saare service pages par hai aur Devanagari me /hi/ par. Aap jis bhasha me aaram se padh sakein, wo chun lijiye."),
]

hub_sec, hub_ld = faq_bits(HUB_FAQ, "Sabse zyada poochhe jaane wale sawal")
hub_bc = json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
    {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://fasttagservice.in/"},
    {"@type": "ListItem", "position": 2, "name": "Hindi help", "item": "https://fasttagservice.in/help/"}]},
    ensure_ascii=False)

hub_xl = ('            <p class="fineprint" style="margin-top:28px">देवनागरी में पढ़िए: '
          '<a href="/hi/">फास्टैग सर्विस — हिंदी</a> &nbsp;·&nbsp; In English: '
          '<a href="/">FASTagService.in</a></p>\n')

(d / "index.html").write_text(render(
    "/help/", "FASTag Hindi Me — Kaise Banaye, Recharge, KYC Aur Blacklist",
    "FASTag ke sawal Hindi me — kaise banaye, recharge kaise kare, KYC, balance check, blacklist kaise hataye aur e-challan. Seedha jawab, bina jhoothe waade.",
    "FASTag ke sawal, Hindi me seedha jawab",
    "Jo sawal log sabse zyada poochte hain, unka chhota aur saaf jawab. Koi ghumav nahi, koi jhootha waada nahi.",
    # cards first, FAQ last: the grid is what a visitor came for
    HUB_BODY, "", HUB_TAIL.replace("@CARDS@", cards), hub_ld, hub_bc,
    "help-index.png", hub_xl, hub_sec))

print("help pages: %d (+1 hub)" % len(G))
