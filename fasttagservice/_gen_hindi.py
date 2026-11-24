#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate the Hindi section at /hi/.

A large share of FASTag searches in UP, Delhi NCR and Maharashtra are typed in
Hindi. The English pages cannot rank for those: Google will not surface an
English page for a Devanagari query unless nothing better exists.

Each Hindi page is paired with its English counterpart by reciprocal hreflang
(hi-IN / en-IN / x-default), so Google treats them as the same page in two
languages rather than as duplicates competing with each other.

The Hindi here is written, not machine-translated, and uses the words drivers
actually use -- गाड़ी नंबर rather than वाहन संख्या, रिचार्ज rather than
पुनर्भरण. It should still be read by a native speaker before anyone relies on
it for anything legal; it is service copy, not a contract.
"""
import pathlib, html, json

WA, PHONE_D = "919452181700", "+91 94521 81700"
ADDR = "शिवराज नगर, रहाटणी, पिंपरी-चिंचवड, महाराष्ट्र 411017"

PAGES = [
 dict(slug="", en="", title="फास्टैग सर्विस — नया टैग, रिचार्ज, KYC और ई-चालान",
   desc="हर फास्टैग ज़रूरत एक जगह — नया टैग, तुरंत रिचार्ज, KYC अपडेट, ब्लैकलिस्ट हटवाना और ई-चालान चेक। WhatsApp " + PHONE_D + "।",
   h1="हर फास्टैग ज़रूरत, एक ही जगह",
   lead="नया फास्टैग, तुरंत रिचार्ज, KYC अपडेट, टैग बदलवाना और NHAI सालाना पास — सब कुछ WhatsApp पर, बिना टोल बूथ की लाइन के।",
   body="""
            <h2>हम क्या करते हैं</h2>
            <p>हम एक स्वतंत्र फास्टैग सेवा प्रदाता हैं। हर NETC बैंक के फास्टैग पर काम करते हैं — किसी एक बैंक से बंधे नहीं हैं — इसलिए आपको वही टैग मिलता है जो आपकी गाड़ी और आपकी सुविधा के हिसाब से सही हो।</p>
            <ul class="ticks">
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <a href="/hi/naya-fastag">नया फास्टैग</a> — कार से लेकर ट्रक और बस तक, हर गाड़ी के लिए</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <a href="/hi/fastag-recharge">रिचार्ज</a> — किसी भी बैंक का टैग, मिनटों में</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <a href="/hi/fastag-kyc">KYC अपडेट</a> — टैग को चालू रखने के लिए सबसे ज़रूरी काम</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <a href="/hi/fastag-badalna">टैग बदलवाना और ब्लैकलिस्ट हटवाना</a></li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <a href="/hi/e-challan">ई-चालान चेक</a> — गाड़ी पर कितने चालान बाकी हैं</li>
            </ul>

            <h2>कैसे काम होता है</h2>
            <p>बस गाड़ी नंबर WhatsApp कर दीजिए। हम बता देंगे कि टैग में दिक्कत पैसे की है, KYC की है, या बैंक ने उसे ब्लॉक कर रखा है — ये तीनों टोल प्लाज़ा पर एक जैसी ही दिखती हैं, पर इनका इलाज अलग-अलग है।</p>
            <p>नया टैग चाहिए तो RC की फोटो और गाड़ी नंबर भेजिए। हम पहले गाड़ी की सही क्लास पक्की करते हैं — गलत क्लास का टैग हर प्लाज़ा पर ज़्यादा पैसे कटवाता है — उसके बाद ही टैग जारी होता है।</p>

            <h2>हम क्या नहीं कर सकते</h2>
            <div class="callout"><strong>हम NHAI, IHMCL, NPCI या कोई बैंक नहीं हैं।</strong> हम किसी के आधिकारिक चैनल नहीं हैं। टैग हमेशा बैंक जारी करता है; हम बस वह काम आसान करते हैं।</div>
            <p>और एक बात साफ़ कह देना ज़रूरी है: <strong>कोई भी ई-चालान माफ़ या रद्द नहीं करा सकता।</strong> चालान या तो भरा जाता है, या संबंधित अदालत में चुनौती दी जाती है। जो कोई पैसे लेकर चालान "ख़त्म" कराने का दावा करे, उससे दूर रहिए।</p>
            <p>हम किसी बैंक का कस्टमर केयर नंबर भी नहीं छापते। नंबर बदलते रहते हैं, और गलत नंबर न होने से भी बुरा है — ठग इसी तरह के नकली हेल्पलाइन नंबर डालकर OTP और कार्ड की जानकारी निकालते हैं। नंबर हमेशा अपने बैंक की ऐप या पासबुक से लीजिए।</p>

            <h2>कहाँ-कहाँ सेवा देते हैं</h2>
            <p>हमारा काउंटर पिंपरी-चिंचवड में है, पर गाड़ी भारत में कहीं की भी रजिस्टर्ड हो, काम हो जाता है। <a href="/hi/noida">नोएडा</a>, <a href="/hi/greater-noida">ग्रेटर नोएडा</a>, <a href="/hi/delhi">दिल्ली</a>, <a href="/hi/ayodhya">अयोध्या</a>, <a href="/hi/ambedkar-nagar">अंबेडकर नगर</a> और <a href="/hi/pune">पुणे</a> के लिए अलग पेज बनाए हैं, जहाँ वहाँ के टोल प्लाज़ा और RTO की जानकारी है।</p>
"""),

 dict(slug="naya-fastag", en="services/new-fastag", title="नया फास्टैग कैसे बनवाएं — किसी भी बैंक से",
   desc="नया फास्टैग बनवाना है? RC और गाड़ी नंबर WhatsApp कीजिए। हर NETC बैंक, हर गाड़ी क्लास, ज़्यादातर मामलों में उसी दिन।",
   h1="नया फास्टैग कैसे बनवाएं",
   lead="RC की फोटो और गाड़ी नंबर — इतने से काम शुरू हो जाता है। बाकी हम देख लेते हैं।",
   body="""
            <h2>क्या-क्या चाहिए</h2>
            <ul class="ticks">
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>RC</strong> — आगे और पीछे, दोनों तरफ़ की फोटो</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>गाड़ी की फोटो</strong> — जिसमें नंबर प्लेट साफ़ दिखे</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>मालिक का कोई एक ID</strong> — आधार, PAN, ड्राइविंग लाइसेंस या पासपोर्ट</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>कमर्शियल गाड़ी</strong> हो तो परमिट और फ़िटनेस सर्टिफ़िकेट भी</li>
            </ul>

            <h2>गाड़ी की क्लास सबसे ज़रूरी चीज़ है</h2>
            <p>फास्टैग का रेट गाड़ी की क्लास से तय होता है, शहर या बैंक से नहीं। प्राइवेट कार, जीप और वैन क्लास 4 में आती हैं; कमर्शियल गाड़ियाँ एक्सल की गिनती के हिसाब से क्लास 5 से 16 तक। अगर टैग गलत क्लास में जारी हो गया, तो जब तक वह टैग चलेगा, हर प्लाज़ा पर गलत रेट कटता रहेगा। इसीलिए हम टैग जारी होने से पहले RC से क्लास मिलाते हैं।</p>

            <h2>कौन-सा बैंक चुनें</h2>
            <p>सच यह है कि टोल प्लाज़ा पर कोई फ़र्क़ नहीं पड़ता। हर NETC टैग हर NETC लेन में एक जैसा ही पढ़ा जाता है। फ़र्क़ सिर्फ़ इसमें है कि रिचार्ज करना आपके लिए कितना आसान रहेगा और आपके कागज़ किस बैंक की KYC में आसानी से फ़िट होते हैं। जो पेज कहे कि फलाँ बैंक का टैग सड़क पर "तेज़" चलता है, वह आपको कुछ बेच रहा है।</p>
"""),

 dict(slug="fastag-recharge", en="services/fastag-recharge", title="फास्टैग रिचार्ज कैसे करें — किसी भी बैंक का टैग",
   desc="फास्टैग रिचार्ज किसी भी NETC बैंक पर, मिनटों में। गाड़ी नंबर और रकम WhatsApp कीजिए — कहीं जाने की ज़रूरत नहीं।",
   h1="फास्टैग रिचार्ज कैसे करें",
   lead="गाड़ी नंबर और रकम भेजिए, टैप हो जाएगा। कौन-सा बैंक है, यह आपको याद रखने की ज़रूरत नहीं।",
   body="""
            <h2>कितना बैलेंस रखना चाहिए</h2>
            <p>इतना कि आने-जाने दोनों तरफ़ का टोल निकल जाए, सिर्फ़ जाने भर का नहीं। यह बात बंद (closed) एक्सप्रेसवे पर सबसे ज़्यादा मायने रखती है — जैसे आगरा-लखनऊ या पूर्वांचल एक्सप्रेसवे — जहाँ पूरे सफ़र का पैसा निकलते वक़्त एक साथ कटता है। खुले प्लाज़ा पर जो बैलेंस निकल जाता, वही एक्सप्रेसवे के एग्ज़िट पर फेल हो सकता है, और वहाँ रुककर बहस करने की जगह भी नहीं होती।</p>

            <h2>रिचार्ज किया फिर भी टैग नहीं चला?</h2>
            <p>तीन में से कोई एक वजह होती है: बैंक ने अभी रकम चढ़ाई नहीं, टैग पैसे की नहीं बल्कि KYC की वजह से ब्लॉक है, या रिचार्ज किसी और गाड़ी नंबर पर चला गया। गाड़ी नंबर भेजिए, हम असली वजह देखकर बताएंगे — अंदाज़े से पैसे खर्च करने की ज़रूरत नहीं।</p>
"""),

 dict(slug="fastag-kyc", en="services/fastag-kyc-update", title="फास्टैग KYC अपडेट कैसे करें — घर बैठे",
   desc="फास्टैग KYC अपडेट या री-KYC — RC और एक ID WhatsApp कीजिए। KYC अटकी हो तो बैलेंस होने पर भी टैग नहीं चलता।",
   h1="फास्टैग KYC अपडेट",
   lead="बैलेंस भरा होने पर भी टैग न चले, तो दस में से नौ बार वजह KYC होती है।",
   body="""
            <h2>यह इतना ज़रूरी क्यों है</h2>
            <p>RBI के नियम के मुताबिक़ टैग के पीछे जो वॉलेट है, उसकी KYC पूरी होनी चाहिए। अधूरी या पुरानी पड़ चुकी KYC पर बैंक टैग को हॉटलिस्ट कर देता है — और हॉटलिस्टेड टैग प्लाज़ा पर ठीक वैसे ही मना होता है जैसे खाली टैग। प्लाज़ा वाला आपको यह नहीं बता सकता कि दोनों में से कौन-सी बात है।</p>

            <h2>क्या चाहिए</h2>
            <p>गाड़ी की RC और मालिक का कोई एक ID — आधार, PAN, ड्राइविंग लाइसेंस या पासपोर्ट। कमर्शियल गाड़ी के लिए परमिट और फ़िटनेस भी। कभी-कभी बैंक एक ऐसा स्टेप माँगता है जो सिर्फ़ खाताधारक ही कर सकता है; ऐसा हो तो हम साफ़ बता देते हैं कि आपको क्या करना है, अधर में नहीं छोड़ते।</p>
"""),

 dict(slug="fastag-badalna", en="services/fastag-replacement", title="फास्टैग ब्लॉक या ब्लैकलिस्ट? अनब्लॉक और हॉटलिस्ट हटवाना",
   desc="फास्टैग ब्लॉक, ब्लैकलिस्ट या हॉटलिस्ट हो गया? वजह पहले पता कीजिए — बैलेंस, KYC या बैंक का हॉटलिस्ट। उसी हिसाब से अनब्लॉक या नया टैग।",
   h1="फास्टैग ब्लॉक या ब्लैकलिस्ट? अनब्लॉक कराइए",
   lead="ब्लॉक, ब्लैकलिस्ट और हॉटलिस्ट — तीनों का मतलब एक ही है: बैंक ने टैग पर रोक लगा दी है। हर बंद टैग को बदलने की ज़रूरत नहीं होती, पहले वजह देखनी चाहिए।",
   body="""
            <h2>टैग कब बदलवाना पड़ता है</h2>
            <p>जब दिक्कत टैग में ही हो — वह टूट गया हो, किनारे से उखड़ गया हो, या बैलेंस और KYC दोनों ठीक होने के बावजूद प्लाज़ा पर पढ़ा न जा रहा हो। अगर वजह बैलेंस या KYC है, तो नया टैग लेना पैसे की बर्बादी है, और हम आपको यही कहेंगे।</p>

            <h2>विंडस्क्रीन से उखड़ा टैग दोबारा नहीं चिपकता</h2>
            <p>यह जानबूझकर ऐसा बनाया गया है, ताकि एक टैग को कई गाड़ियों में न घुमाया जा सके। एक बार निकलने के बाद टैग काम करना बंद कर देता है, और दोबारा चिपकाने पर हॉटलिस्ट हो जाता है। उसी RC पर नया टैग जारी कराना पड़ता है।</p>
"""),

 dict(slug="e-challan", en="services/e-challan", title="ई-चालान कैसे चेक करें — गाड़ी नंबर से",
   desc="गाड़ी पर कितने ई-चालान बाकी हैं, गाड़ी नंबर से पता कीजिए। चालान माफ़ कोई नहीं करा सकता — हम सच बताते हैं।",
   h1="ई-चालान कैसे चेक करें",
   lead="गाड़ी नंबर भेजिए — कौन-सा चालान, कब का, और कहाँ का, सब बता देंगे।",
   body="""
            <div class="callout"><strong>चालान माफ़ कराने का दावा झूठ है।</strong> ई-चालान या तो भरा जाता है, या संबंधित अथॉरिटी/अदालत में चुनौती दी जाती है। हम चालान देख सकते हैं और समझा सकते हैं — रद्द नहीं करा सकते, और न ही कोई और करा सकता है। जो पैसे लेकर यह दावा करे, वह ठग है।</div>

            <h2>चालान छोड़ देने से क्या होता है</h2>
            <p>वह अपने आप ख़त्म नहीं होता। बकाया चालान गाड़ी की फ़िटनेस और रजिस्ट्रेशन के कामों में अड़ंगा डालते हैं, गाड़ी बेचते वक़्त सामने आते हैं, और कई राज्यों में अदालत का नोटिस तक आ जाता है। समय रहते देख लेना सस्ता पड़ता है।</p>

            <h2>टोल कटना और चालान एक चीज़ नहीं है</h2>
            <p>फास्टैग से जो पैसा कटता है, वह सड़क इस्तेमाल करने की फ़ीस है। ई-चालान ट्रैफ़िक या परिवहन विभाग का जुर्माना है। दोनों अलग सिस्टम हैं, और टोल कटने से कभी चालान नहीं बनता।</p>
"""),
]

CITIES = [
 dict(slug="noida", en="cities/fastag-noida", name="नोएडा", rto="UP 16",
   corr="यमुना एक्सप्रेसवे, NH 9 और ईस्टर्न पेरिफेरल एक्सप्रेसवे",
   extra="<p>नोएडा की एक ख़ास बात यह है कि शहर के अंदर हफ़्तों गाड़ी चलाइए, एक भी प्लाज़ा नहीं आएगा — और यमुना एक्सप्रेसवे पर चढ़ते ही एक ही दिन में कई सौ रुपये कट जाएंगे। इसी वजह से टैग का बैलेंस चुपचाप नीचे खिसक जाता है और महीने की पहली ही कटौती फेल हो जाती है।</p><p>DND फ़्लाईवे पर 2016 से कोई टोल नहीं है, और नोएडा-ग्रेटर नोएडा एक्सप्रेसवे पर भी कोई प्लाज़ा नहीं है। टैग की ज़रूरत वहाँ से शुरू होती है जहाँ ये सड़कें यमुना एक्सप्रेसवे या NH 9 से मिलती हैं।</p>"),
 dict(slug="greater-noida", en="cities/fastag-greater-noida", name="ग्रेटर नोएडा", rto="UP 16",
   corr="यमुना एक्सप्रेसवे, ईस्टर्न पेरिफेरल एक्सप्रेसवे और NH 34",
   extra="<p>परी चौक से यमुना एक्सप्रेसवे सीधे जेवर, मथुरा और आगरा की तरफ़ निकलता है। जेवर एयरपोर्ट शुरू होने के बाद टैक्सी और कैब वालों के लिए यह रोज़ दो बार का सफ़र बन गया है — और एक्सप्रेसवे दूरी के हिसाब से पैसा काटता है, इसलिए कमर्शियल गाड़ी की क्लास सही होना यहाँ सबसे ज़्यादा मायने रखता है।</p><p>कासना, सूरजपुर और इकोटेक सेक्टरों की माल ढोने वाली गाड़ियाँ लगातार टोल वाली सड़कों पर रहती हैं। कई गाड़ियाँ हों तो हम एक साथ टैग जारी कराते हैं और एक ही जगह से रिचार्ज संभालते हैं।</p>"),
 dict(slug="delhi", en="cities/fastag-delhi", name="दिल्ली", rto="DL",
   corr="NH 48, दिल्ली-मेरठ एक्सप्रेसवे, ईस्टर्न और वेस्टर्न पेरिफेरल, द्वारका एक्सप्रेसवे",
   extra="<p>दिल्ली की सबसे ज़रूरी बात जो ज़्यादातर पेज नहीं बताते: <strong>कमर्शियल गाड़ियों के लिए सिर्फ़ फास्टैग काफ़ी नहीं है।</strong> दिल्ली में घुसने वाली माल गाड़ियों से टोल और ECC बॉर्डर पर MCD के अलग RFID टैग से कटता है। वह NETC फास्टैग से अलग सिस्टम है और उसमें पैसे अलग से डालने पड़ते हैं। दोनों चालू होने चाहिए।</p><p>प्राइवेट कार के लिए मामला आसान है — एक टैग NH 48, मेरठ और मुंबई एक्सप्रेसवे, और दोनों पेरिफेरल रिंग पर चल जाता है। DND पर टोल नहीं है, और दिल्ली-दासना वाला हिस्सा भी मुफ़्त है।</p>"),
 dict(slug="ayodhya", en="cities/fastag-ayodhya", name="अयोध्या", rto="UP 42",
   corr="NH 27 (लखनऊ-गोरखपुर), पूर्वांचल एक्सप्रेसवे के इंटरचेंज और NH 330",
   extra="<p>अयोध्या आने वाली ज़्यादातर गाड़ियाँ आम कार नहीं होतीं — टेम्पो ट्रैवलर, मिनी बस और पूरी बसें होती हैं। फास्टैग का रेट गाड़ी की कैटेगरी और एक्सल से तय होता है, सवारियों की गिनती से नहीं। टेम्पो ट्रैवलर को कार की क्लास में टैग मिल जाए तो या तो प्लाज़ा गलत पैसे काटेगा या टैग ही हॉटलिस्ट हो जाएगा।</p><p>एक और बात: <strong>₹3,000 वाला सालाना पास कमर्शियल टैक्सी या बस पर नहीं चलता।</strong> वह सिर्फ़ प्राइवेट, नॉन-कमर्शियल कार, जीप और वैन के लिए है। कोई इसे टैक्सी के लिए बेचे तो समझ लीजिए कि बात सही नहीं है।</p>"),
 dict(slug="ambedkar-nagar", en="cities/fastag-ambedkar-nagar", name="अंबेडकर नगर", rto="UP 45",
   corr="पूर्वांचल एक्सप्रेसवे, NH 233 (अकबरपुर-आज़मगढ़) और अयोध्या रोड",
   extra="<p>पूर्वांचल एक्सप्रेसवे ज़िले से होकर गुज़रता है और अकबरपुर के पास इंटरचेंज है। यह बंद (closed) टोल सिस्टम है — टैग चढ़ते वक़्त पढ़ा जाता है और पूरे सफ़र का पैसा उतरते वक़्त एक साथ कटता है। इसका मतलब यह है कि एक्सप्रेसवे पर चढ़ने से <em>पहले</em> पूरे सफ़र भर का बैलेंस होना चाहिए।</p><p>टांडा का कपड़ा कारोबार और जलालपुर-अकबरपुर की माल गाड़ियाँ इसी रास्ते लखनऊ और वाराणसी जाती हैं। माल गाड़ी के लिए एक्सल के हिसाब से सही क्लास सबसे बड़ी बचत है।</p>"),
 dict(slug="pune", en="pune", name="पुणे", rto="MH 12",
   corr="मुंबई-पुणे एक्सप्रेसवे, NH 48, NH 60 (नाशिक) और NH 65 (सोलापुर)",
   extra="<p>हमारा काउंटर यहीं है — शिवराज नगर, रहाटणी, पिंपरी-चिंचवड। चाहें तो RC लेकर आ जाइए, पर रिचार्ज, KYC, स्टेटस चेक और चालान देखना सब WhatsApp पर ही हो जाता है।</p><p>मुंबई-पुणे एक्सप्रेसवे पर दोनों तरफ़ पैसा कटता है — जाते वक़्त उर्से, लौटते वक़्त खालापुर। सिर्फ़ एक तरफ़ का बैलेंस रखकर निकले लोग अक्सर शाम को लौटते वक़्त फँसते हैं। एक और बात जो पुणे वालों के काम की है: <strong>मुंबई-पुणे एक्सप्रेसवे NHAI का प्लाज़ा नहीं है</strong>, इसलिए ₹3,000 वाला सालाना पास वहाँ नहीं चलता — उसका टोल बैलेंस से ही कटेगा।</p>"),
]

FAQ = [
 ("फास्टैग कैसे बनवाएं?",
  "RC की फोटो और गाड़ी नंबर WhatsApp पर " + PHONE_D + " भेज दीजिए। हम गाड़ी की सही क्लास पक्की करके टैग जारी कराते हैं और बता देते हैं कि कहाँ से लेना है या कहाँ भेजना है। ज़्यादातर मामलों में उसी दिन हो जाता है।"),
 ("क्या घर बैठे फास्टैग रिचार्ज हो सकता है?",
  "हाँ। गाड़ी नंबर और रकम भेजिए, किसी भी NETC बैंक का टैग मिनटों में रिचार्ज हो जाता है। कहीं जाने की ज़रूरत नहीं।"),
 ("बैलेंस होने के बाद भी टैग क्यों नहीं चल रहा?",
  "आमतौर पर KYC की वजह से। अधूरी या पुरानी KYC पर बैंक टैग हॉटलिस्ट कर देता है, और प्लाज़ा पर वह बिल्कुल खाली टैग जैसा ही मना होता है। गाड़ी नंबर भेजिए, हम असली वजह देखकर बताएंगे।"),
 ("क्या आप ई-चालान माफ़ करा सकते हैं?",
  "नहीं, और कोई नहीं करा सकता। चालान या तो भरा जाता है या अदालत में चुनौती दी जाती है। हम चालान देख सकते हैं और समझा सकते हैं, बस। जो पैसे लेकर माफ़ कराने का दावा करे, उससे बचिए।"),
 ("₹3,000 वाला सालाना पास किसके लिए है?",
  "सिर्फ़ प्राइवेट, नॉन-कमर्शियल कार, जीप और वैन के लिए। यह एक साल या 200 ट्रिप, जो पहले पूरा हो, तक NHAI के नेशनल हाईवे प्लाज़ा पर चलता है। कमर्शियल टैक्सी, बस और माल गाड़ी इसमें नहीं आतीं।"),
 ("क्या एक ही टैग दूसरी गाड़ी में लगाया जा सकता है?",
  "नहीं। टैग एक ही रजिस्ट्रेशन नंबर पर जारी होता है और विंडस्क्रीन से उखड़ते ही काम करना बंद कर देता है। दोबारा चिपकाने पर हॉटलिस्ट हो जाता है। नई गाड़ी के लिए उसी की RC पर नया टैग लेना पड़ता है।"),
]

TPL = """<!DOCTYPE html>
<html lang="hi">
<head>
    <meta charset="UTF-8">
    <script>document.documentElement.className+=" js";</script>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <meta name="description" content="{desc}">
    <meta name="robots" content="index, follow, max-image-preview:large">
    <meta name="theme-color" content="#10202B">
    <link rel="canonical" href="https://fasttagservice.in/hi/{slug_path}">
    <link rel="alternate" hreflang="hi-IN" href="https://fasttagservice.in/hi/{slug_path}">
    <link rel="alternate" hreflang="en-IN" href="https://fasttagservice.in/{en_path}">
    <link rel="alternate" hreflang="x-default" href="https://fasttagservice.in/{en_path}">
    <meta property="og:type" content="website">
    <meta property="og:title" content="{title}">
    <meta property="og:description" content="{desc}">
    <meta property="og:image" content="https://fasttagservice.in/assets/og/{og}">
    <meta property="og:image:width" content="1200">
    <meta property="og:image:height" content="630">
    <meta property="og:url" content="https://fasttagservice.in/hi/{slug_path}">
    <meta property="og:site_name" content="FASTag Service">
    <meta property="og:locale" content="hi_IN">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{title}">
    <meta name="twitter:description" content="{desc}">
    <meta name="twitter:image" content="https://fasttagservice.in/assets/og/{og}">
    <link rel="icon" href="/favicon.ico" sizes="32x32">
    <link rel="icon" type="image/svg+xml" href="/assets/images/logo.svg">
    <link rel="apple-touch-icon" href="/assets/images/apple-touch-icon.png">
    <link rel="preload" href="/assets/fonts/plus-jakarta-sans-latin.woff2" as="font" type="font/woff2" crossorigin>
    <link rel="preload" href="/assets/fonts/noto-sans-devanagari.woff2" as="font" type="font/woff2" crossorigin>
    <link rel="stylesheet" href="/assets/css/fonts.css">
    <link rel="stylesheet" href="/assets/css/style.css">
    <link rel="stylesheet" href="/assets/css/subpage.css">
    <script type="application/ld+json">
    {breadcrumb}
    </script>
{faq_ld}    <!-- Google Analytics 4 -->
    <script async src="https://www.googletagmanager.com/gtag/js?id=G-8Y0YVRBM8Q"></script>
    <script>
      window.dataLayer = window.dataLayer || [];
      function gtag(){{dataLayer.push(arguments);}}
      gtag('js', new Date());
      gtag('config', 'G-8Y0YVRBM8Q');
    </script>
</head>
<body>

<nav class="navbar" id="navbar">
    <div class="container">
        <a href="/hi/" class="brand" aria-label="फास्टैग सर्विस होम">
            <img src="/assets/images/logo.svg" alt="FASTag Service logo" width="36" height="36">
            <span><span class="bt">FASTag<span class="in">Service</span></span><span class="bs">टैग · रिचार्ज · KYC</span></span>
        </a>
        <ul class="nav-menu" id="navMenu">
            <li><a href="/hi/">होम</a></li>
            <li><a href="/hi/naya-fastag">नया टैग</a></li>
            <li><a href="/hi/fastag-recharge">रिचार्ज</a></li>
            <li><a href="/hi/fastag-kyc">KYC</a></li>
            <li><a href="/hi/e-challan">ई-चालान</a></li>
            <li><a href="https://wa.me/{wa}?text=%E0%A4%A8%E0%A4%AE%E0%A4%B8%E0%A5%8D%E0%A4%A4%E0%A5%87" class="nav-cta">WhatsApp</a></li>
        </ul>
        <button class="hamburger" id="hamburger" aria-label="मेन्यू"><span></span><span></span><span></span></button>
    </div>
</nav>

<header class="subhero">
    <div class="container">
        <div class="crumb"><a href="/hi/">होम</a> / {crumb}</div>
        <h1>{h1}</h1>
        <p>{lead}</p>
        <div class="hero-ctas">
            <a href="https://wa.me/{wa}?text=%E0%A4%A8%E0%A4%AE%E0%A4%B8%E0%A5%8D%E0%A4%A4%E0%A5%87" class="btn btn-wa"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-whatsapp"/></svg> WhatsApp कीजिए</a>
            <a href="tel:+{wa}" class="btn btn-ghost"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-phone"/></svg> {phone_d}</a>
        </div>
    </div>
</header>

<section class="section">
    <div class="container">
        <div class="prose" style="max-width:820px;margin:0 auto">
{body}
            <p class="fineprint" style="margin-top:28px">Read this page in English: <a href="/{en_path}">{en_label}</a> &nbsp;·&nbsp; Roman Hindi me: <a href="/help/">FASTag help</a></p>
        </div>
    </div>
</section>
{faq_block}
<footer class="footer">
    <div class="container">
        <div class="footer-grid">
            <div class="footer-brand">
                <a href="/hi/" class="brand"><img src="/assets/images/logo.svg" alt="FASTag Service" width="42" height="42"><span><span class="bt">FASTag<span class="in" style="color:var(--accent)">Service</span></span><span class="bs">टैग · रिचार्ज · KYC</span></span></a>
                <p>नया फास्टैग, रिचार्ज, KYC, टैग बदलवाना और ई-चालान — हर गाड़ी के लिए, पूरे भारत में।</p>
                <div class="socials"><a href="https://wa.me/{wa}" aria-label="WhatsApp"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-whatsapp"/></svg></a><a href="tel:+{wa}" aria-label="कॉल"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-phone"/></svg></a></div>
            </div>
            <div><h3>सेवाएँ</h3><ul class="footer-links"><li><a href="/hi/naya-fastag">नया फास्टैग</a></li><li><a href="/hi/fastag-recharge">रिचार्ज</a></li><li><a href="/hi/fastag-kyc">KYC अपडेट</a></li><li><a href="/hi/fastag-badalna">टैग बदलवाना</a></li><li><a href="/hi/e-challan">ई-चालान</a></li></ul></div>
            <div><h3>शहर</h3><ul class="footer-links"><li><a href="/hi/noida">नोएडा</a></li><li><a href="/hi/greater-noida">ग्रेटर नोएडा</a></li><li><a href="/hi/delhi">दिल्ली</a></li><li><a href="/hi/ayodhya">अयोध्या</a></li><li><a href="/hi/ambedkar-nagar">अंबेडकर नगर</a></li><li><a href="/hi/pune">पुणे</a></li></ul></div>
            <div class="footer-contact"><h3>संपर्क</h3><div class="row"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-phone"/></svg><span>{phone_d}</span></div><div class="row"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-pin"/></svg><span>{addr}</span></div></div>
        </div>
        <div class="footer-geo"><span>लोकप्रिय क्षेत्र:</span><a href="/pune">पुणे</a><a href="/cities/fastag-mumbai">मुंबई</a><a href="/cities/fastag-noida">नोएडा</a><a href="/cities/fastag-ambedkar-nagar">अंबेडकर नगर</a><a href="/cities/fastag-ahmedabad">अहमदाबाद</a><a href="/cities/fastag-vadodara">वडोदरा (बड़ौदा)</a><a href="/cities/fastag-mehsana">मेहसाणा</a><a href="/cities/fastag-patan">पाटण</a><a href="/cities/">सभी शहर</a></div>
        <div class="footer-geo"><span>English:</span><a href="/help/">FASTag Hindi me (Roman)</a><a href="/">Home</a><a href="/cities/">All cities</a><a href="/banks/">Banks</a><a href="/about">About</a><a href="/contact">Contact</a></div>
        <div class="footer-geo"><span>बैंक के अनुसार:</span><a href="/banks/sbi-fastag">SBI</a><a href="/banks/hdfc-fastag">HDFC</a><a href="/banks/icici-fastag">ICICI</a><a href="/banks/axis-bank-fastag">Axis</a><a href="/banks/kotak-fastag">Kotak</a><a href="/banks/idfc-first-fastag">IDFC FIRST</a><a href="/banks/bank-of-baroda-fastag">Bank of Baroda</a><a href="/banks/airtel-payments-bank-fastag">Airtel</a><a href="/banks/paytm-fastag-migration">Paytm</a><a href="/banks/">सभी बैंक</a></div>
        <div class="footer-bottom"><div>© <span id="year">2026</span> FASTagService.in</div><div><a href="/about">About</a> · <a href="/contact">Contact</a> · <a href="/privacy-policy">Privacy policy</a> · <a href="/refund-policy">Refunds</a> · <a href="/terms">Terms</a></div></div>
    </div>
    <div class="disclaimer"><div class="container">FASTagService.in एक स्वतंत्र फास्टैग सेवा प्रदाता है। हम NHAI, IHMCL, NPCI, किसी जारीकर्ता बैंक या किसी ट्रैफ़िक/परिवहन विभाग से संबद्ध नहीं हैं और न ही उनके आधिकारिक चैनल हैं। "FASTag" और बैंकों के नाम उनके अपने ट्रेडमार्क हैं।</div></div>
</footer>

<div class="mbar" aria-label="संपर्क">
  <a class="btn btn-ghost" href="tel:+919452181700"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-phone"/></svg> कॉल करें</a>
  <a class="btn btn-wa" href="https://wa.me/{wa}?text=%E0%A4%A8%E0%A4%AE%E0%A4%B8%E0%A5%8D%E0%A4%A4%E0%A5%87" target="_blank" rel="noopener"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-whatsapp"/></svg> WhatsApp</a>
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
           '        <div class="section-head center"><span class="eyebrow">सवाल-जवाब</span>'
           '<h2 class="section-title">' + heading + '</h2></div>\n'
           '        <div class="faq-list" style="max-width:820px;margin:0 auto">\n'
           + items + '\n        </div>\n    </div>\n</section>\n')
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": "hi-IN",
          "mainEntity": [{"@type": "Question", "name": q,
                          "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}
    return sec, ('    <script type="application/ld+json">\n    '
                 + json.dumps(ld, ensure_ascii=False) + '\n    </script>\n')


def write(slug, en, title, desc, h1, lead, body, crumb, qa, faq_head, og):
    slug_path = "" if slug == "" else slug
    sec, ld = faq_bits(qa, faq_head)
    bc = json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "होम", "item": "https://fasttagservice.in/hi/"}]
        + ([] if slug == "" else [{"@type": "ListItem", "position": 2, "name": crumb,
                                   "item": "https://fasttagservice.in/hi/" + slug}])}, ensure_ascii=False)
    out = TPL.format(title=html.escape(title), desc=html.escape(desc), slug_path=slug_path,
                     en_path=en + ("" if en == "" else ""), og=og, breadcrumb=bc, faq_ld=ld,
                     crumb=crumb, h1=html.escape(h1), lead=html.escape(lead), body=body,
                     faq_block=sec, wa=WA, phone_d=PHONE_D, addr=ADDR,
                     en_label="English version")
    d = pathlib.Path("hi")
    (d / ("index.html" if slug == "" else slug + ".html")).write_text(out)


for p in PAGES:
    og = ("index" if p["en"] == "" else p["en"].replace("/", "-")) + ".png"
    write(p["slug"], p["en"], p["title"], p["desc"], p["h1"], p["lead"], p["body"],
          p["h1"], FAQ, "अक्सर पूछे जाने वाले सवाल", og)

for c in CITIES:
    body = ("""
            <h2>%(name)s में फास्टैग</h2>
            <p>%(name)s की गाड़ियाँ <strong>%(rto)s</strong> सीरीज़ में रजिस्टर होती हैं। यहाँ के ड्राइवर जिन टोल रास्तों पर सबसे ज़्यादा चलते हैं वे हैं — %(corr)s। इन सब पर NETC फास्टैग ही चलता है।</p>
            %(extra)s

            <h2>हम %(name)s के लिए क्या करते हैं</h2>
            <ul class="ticks">
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <a href="/hi/naya-fastag">नया फास्टैग</a> — हर गाड़ी क्लास के लिए</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <a href="/hi/fastag-recharge">रिचार्ज</a> — किसी भी बैंक का टैग</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <a href="/hi/fastag-kyc">KYC अपडेट</a> और री-KYC</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <a href="/hi/fastag-badalna">टैग बदलवाना</a> और ब्लैकलिस्ट हटवाना</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <a href="/hi/e-challan">ई-चालान चेक</a></li>
            </ul>
            <div class="callout"><strong>%(name)s में कहीं भी।</strong> रिचार्ज, KYC, स्टेटस चेक और चालान देखना — सब WhatsApp पर हो जाता है। बस गाड़ी नंबर भेजिए।</div>
""" % c)
    write(c["slug"], c["en"], "%s में फास्टैग सर्विस — नया टैग, रिचार्ज, KYC" % c["name"],
          "%s (%s) में फास्टैग सेवा — नया टैग, तुरंत रिचार्ज, KYC अपडेट और ई-चालान चेक। WhatsApp %s।" % (c["name"], c["rto"], PHONE_D),
          "%s में फास्टैग सर्विस" % c["name"],
          "%s की गाड़ियों के लिए नया टैग, रिचार्ज, KYC और ई-चालान — ज़्यादातर काम WhatsApp पर ही।" % c["name"],
          body, c["name"], FAQ, "%s — अक्सर पूछे जाने वाले सवाल" % c["name"],
          c["en"].replace("/", "-") + ".png")

print("hindi pages: %d" % (len(PAGES) + len(CITIES)))

# --- reciprocal hreflang on the English counterparts -------------------------
# hreflang only works if BOTH sides point at each other. Without the return
# link Google ignores the pairing and may treat the two as duplicates.
PAIRS = {p["en"]: p["slug"] for p in PAGES}
PAIRS.update({c["en"]: c["slug"] for c in CITIES})

n = 0
for en, hi in PAIRS.items():
    f = pathlib.Path("index.html" if en == "" else en + ".html")
    if not f.exists():
        print("  missing English counterpart:", f); continue
    s = src = f.read_text()
    hi_url = "https://fasttagservice.in/hi/" + (hi + "" if hi else "")
    hi_url = "https://fasttagservice.in/hi/" if hi == "" else "https://fasttagservice.in/hi/" + hi
    tag = '    <link rel="alternate" hreflang="hi-IN" href="%s">\n' % hi_url
    if 'hreflang="hi-IN"' in s:
        continue
    anchor = '    <link rel="alternate" hreflang="en-IN"'
    if anchor not in s:
        print("  no en-IN anchor in", f); continue
    i = s.index(anchor)
    s = s[:i] + tag + s[i:]
    # x-default should name the language-neutral default, which is English
    if 'hreflang="x-default"' not in s:
        s = s.replace(tag, tag + '    <link rel="alternate" hreflang="x-default" href="https://fasttagservice.in/%s">\n'
                      % ("" if en == "" else en), 1)
    f.write_text(s); n += 1
print("reciprocal hi-IN hreflang added to %d English pages" % n)
