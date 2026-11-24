#!/usr/bin/env python3
"""Generate FASTag city landing pages for fasttagservice.in.

Each city gets genuinely unique content — RTO code, the real toll corridors
serving that city, local areas and commuter context — so the pages are not
thin duplicates of one another.
"""
import pathlib, html, json, collections

def _esc(x):
    """html.escape for strings that may already carry entities (&ndash; etc.)."""
    return html.escape(html.unescape(x))


WA = "919452181700"
PHONE_D = "+91 94521 81700"

# slug, name, state, state_code, rto, corridors[], areas[], intro, context, nearby[]
CITIES = [
 dict(slug="pune", name="Pune", state="Maharashtra", sc="IN-MH", rto="MH 12",
   corridors=["Mumbai–Pune Expressway","NH 48 (Pune–Bengaluru)","Pune–Nashik Highway","Pune–Solapur Highway"],
   areas=["Kothrud","Hinjewadi","Baner","Aundh","Kharadi","Viman Nagar","Hadapsar","Kondhwa","Katraj","Warje","Shivajinagar","Koregaon Park"],
   intro="Pune sits at the junction of some of India's busiest toll corridors — the Mumbai–Pune Expressway alone sees lakhs of FASTag transactions a day.",
   context="Between the IT commute to Hinjewadi and Kharadi, weekend runs to Lonavala and Mumbai, and the freight moving down NH 48, a working FASTag is not optional in Pune. A blacklisted tag on the Expressway means cash at the booth and a queue you didn't plan for.",
   nearby=["pimpri-chinchwad","mumbai","nashik"]),
 dict(slug="pimpri-chinchwad", name="Pimpri-Chinchwad", state="Maharashtra", sc="IN-MH", rto="MH 14",
   corridors=["Mumbai–Pune Expressway","NH 48","Pune–Nashik Highway","Katraj–Dehu Road Bypass"],
   areas=["Pimpri","Chinchwad","Nigdi","Akurdi","Ravet","Wakad","Bhosari","Moshi","Chikhali","Thergaon","Punawale","Rahatani"],
   intro="Pimpri-Chinchwad is our home ground — our counter is at Shivraj Nagar, Rahatani, minutes from the Expressway entry at Ravet.",
   context="PCMC is an industrial belt: Bhosari MIDC, Chakan's auto plants and thousands of commercial vehicles that live on toll roads. Fleet owners here need tags issued in bulk and recharged without downtime, and that is exactly what we do from the Rahatani counter.",
   nearby=["pune","mumbai","nashik"]),
 dict(slug="mumbai", name="Mumbai", state="Maharashtra", sc="IN-MH", rto="MH 01, MH 02, MH 03",
   corridors=["Mumbai–Pune Expressway","Western Express Highway","Eastern Express Highway","Atal Setu (MTHL)","Mumbai–Nashik Highway"],
   areas=["Andheri","Borivali","Dadar","Bandra","Powai","Chembur","Malad","Goregaon","Mulund","Vikhroli","Kurla","Sion"],
   intro="Every road out of Mumbai is a toll road — the five entry points, the Expressway, and now Atal Setu all run on FASTag.",
   context="Mumbai drivers hit toll plazas before they have even left the city. With the entry-point plazas, the Coastal Road and Atal Setu, a hotlisted tag turns a routine drive into a cash-and-argument stop. We handle issuance, recharge and KYC for Mumbai vehicles remotely over WhatsApp.",
   nearby=["navi-mumbai","thane","pune"]),
 dict(slug="navi-mumbai", name="Navi Mumbai", state="Maharashtra", sc="IN-MH", rto="MH 43",
   corridors=["Mumbai–Pune Expressway","Sion–Panvel Highway","Atal Setu (MTHL)","NH 48"],
   areas=["Vashi","Nerul","Belapur","Kharghar","Panvel","Airoli","Ghansoli","Kopar Khairane","Ulwe","Taloja","Kamothe","Seawoods"],
   intro="Navi Mumbai sits between Atal Setu, the Expressway and the Sion–Panvel corridor — three tolled routes used daily.",
   context="With the new airport corridor and heavy container traffic from JNPT, Navi Mumbai runs on toll roads. Commercial operators here need the right vehicle class on the tag — get the class wrong and the plaza charges more, or hotlists the tag entirely.",
   nearby=["mumbai","thane","pune"]),
 dict(slug="thane", name="Thane", state="Maharashtra", sc="IN-MH", rto="MH 04",
   corridors=["Eastern Express Highway","Mumbai–Nashik Highway","Ghodbunder Road","Mumbai–Pune Expressway"],
   areas=["Ghodbunder Road","Majiwada","Kolshet","Manpada","Wagle Estate","Kalwa","Mumbra","Dombivli","Kalyan","Bhiwandi","Vartak Nagar","Naupada"],
   intro="Thane is the gateway between Mumbai and the Nashik and Gujarat corridors, with Bhiwandi's logistics hub next door.",
   context="Bhiwandi's warehousing belt puts thousands of trucks through Thane's toll plazas every day. For fleet operators that means bulk tags and central recharge; for commuters on Ghodbunder Road it means keeping a balance that survives the daily run.",
   nearby=["mumbai","navi-mumbai","nashik"]),
 dict(slug="nashik", name="Nashik", state="Maharashtra", sc="IN-MH", rto="MH 15",
   corridors=["Mumbai–Agra Highway","Nashik–Pune Highway","Samruddhi Mahamarg","NH 60"],
   areas=["Gangapur Road","College Road","Indira Nagar","Cidco","Panchavati","Deolali","Satpur","Ambad","Nashik Road","Adgaon","Pathardi","Govind Nagar"],
   intro="Nashik sits on the Mumbai–Agra corridor and now connects to Samruddhi Mahamarg, putting it on two heavily tolled routes.",
   context="Nashik's grape and wine belt, its MIDC units at Satpur and Ambad, and the constant pilgrim traffic to Trimbakeshwar and Shirdi all mean regular toll travel. Samruddhi Mahamarg has made Nagpur a same-day drive — but only with a working tag.",
   nearby=["pune","mumbai","chhatrapati-sambhajinagar"]),
 dict(slug="nagpur", name="Nagpur", state="Maharashtra", sc="IN-MH", rto="MH 31",
   corridors=["Samruddhi Mahamarg","NH 44","NH 53","NH 47"],
   areas=["Dharampeth","Sadar","Civil Lines","Manish Nagar","Wardha Road","Hingna","Besa","Trimurti Nagar","Pratap Nagar","Jaripatka","Koradi Road","Kamptee Road"],
   intro="Nagpur is India's road junction — NH 44 and NH 53 cross here, and Samruddhi Mahamarg links it straight to Mumbai.",
   context="As the country's freight crossroads, Nagpur sees enormous commercial vehicle movement. Transport operators running multi-axle trucks need the correct vehicle class on every tag, plus statements they can reconcile — both of which we handle.",
   nearby=["chhatrapati-sambhajinagar","nashik","pune"]),
 dict(slug="chhatrapati-sambhajinagar", name="Chhatrapati Sambhajinagar", state="Maharashtra", sc="IN-MH", rto="MH 20",
   corridors=["Samruddhi Mahamarg","NH 52","Aurangabad–Pune Highway","NH 753"],
   areas=["Cidco","Garkheda","Jalna Road","Beed Bypass","Waluj","Chikalthana","Osmanpura","Ulkanagari","Shahnoorwadi","Padegaon","Harsul","Kanchanwadi"],
   intro="Chhatrapati Sambhajinagar (Aurangabad) connects to Samruddhi Mahamarg and the Jalna and Pune corridors.",
   context="The Waluj and Shendra industrial belts move goods constantly, and tourist traffic to Ajanta and Ellora keeps the highways busy. Samruddhi has cut the Mumbai run dramatically — worth having a tag that actually works before you set off.",
   nearby=["nashik","nagpur","pune"]),
 dict(slug="kolhapur", name="Kolhapur", state="Maharashtra", sc="IN-MH", rto="MH 09",
   corridors=["NH 48 (Pune–Bengaluru)","NH 166","Kolhapur–Ratnagiri Highway"],
   areas=["Rajarampuri","Shahupuri","Kasaba Bawada","Tarabai Park","Nagala Park","Ruikar Colony","Sangli Road","Shivaji Peth","Laxmipuri","Gandhinagar","Ichalkaranji","Kagal"],
   intro="Kolhapur sits on NH 48, the Pune–Bengaluru artery, with steady toll traffic in both directions.",
   context="Kolhapur's foundry and textile units at Kagal and Ichalkaranji run heavy commercial fleets, and pilgrim traffic to Mahalaxmi temple adds to the highway load. Fleet tags and quick recharge matter here.",
   nearby=["pune","satara","solapur"]),
 dict(slug="solapur", name="Solapur", state="Maharashtra", sc="IN-MH", rto="MH 13",
   corridors=["NH 65 (Pune–Hyderabad)","NH 52","Solapur–Vijayapura Highway"],
   areas=["Hotgi Road","Vijapur Road","Akkalkot Road","Jule Solapur","Saat Rasta","Majrewadi","Kumbhari","Hotgi","Sakhar Peth","Budhwar Peth","Ashok Chowk","Modi"],
   intro="Solapur lies on NH 65 between Pune and Hyderabad, a corridor dominated by long-haul freight.",
   context="Solapur's textile mills and the constant pilgrim movement to Pandharpur and Akkalkot keep both commercial and private traffic on tolled highways year-round.",
   nearby=["pune","kolhapur","hyderabad"]),
 dict(slug="satara", name="Satara", state="Maharashtra", sc="IN-MH", rto="MH 11",
   corridors=["NH 48 (Mumbai–Bengaluru)","Satara–Pandharpur Road","NH 965"],
   areas=["Powai Naka","Sadar Bazar","Godoli","Karanje","Shahupuri","Koregaon","Wai","Karad","Phaltan","Mahabaleshwar Road","Limb","Degaon"],
   intro="Satara sits directly on NH 48, one of India's busiest tolled highways.",
   context="Weekend traffic to Mahabaleshwar and Panchgani, plus continuous Mumbai–Bengaluru freight, means Satara drivers pass toll plazas constantly. Keeping a healthy balance avoids the cash queue.",
   nearby=["pune","kolhapur","mumbai"]),
 dict(slug="ahmednagar", name="Ahmednagar", state="Maharashtra", sc="IN-MH", rto="MH 16",
   corridors=["Pune–Nashik Highway","NH 61","Ahmednagar–Aurangabad Road"],
   areas=["Savedi","Kedgaon","Nagapur","Market Yard","Bolhegaon","Sarjepura","Tarakpur","MIDC","Bhingar","Nalegaon","Burudgaon","Pipeline Road"],
   intro="Ahmednagar connects the Pune, Nashik and Aurangabad corridors, with sugar-belt freight moving through year-round.",
   context="The district's sugar factories and dairy cooperatives run large commercial fleets, and Shirdi pilgrim traffic passes through constantly — all of it on tolled routes.",
   nearby=["pune","nashik","chhatrapati-sambhajinagar"]),
 dict(slug="delhi", name="Delhi", state="Delhi", sc="IN-DL", rto="DL",
   corridors=["NH 44","NH 48","Delhi–Meerut Expressway","Eastern & Western Peripheral Expressway","Dwarka Expressway"],
   areas=["Dwarka","Rohini","Saket","Vasant Kunj","Janakpuri","Pitampura","Karol Bagh","Lajpat Nagar","Mayur Vihar","Narela","Najafgarh","Okhla"],
   intro="Delhi is ringed by tolled expressways — the Peripheral Expressways, Delhi–Meerut and Dwarka Expressway all run on FASTag.",
   context="With the Eastern and Western Peripheral Expressways diverting through-traffic and the Delhi–Meerut Expressway carrying daily commuters, a Delhi vehicle without a working tag pays double at every plaza. We handle Delhi NCR vehicles remotely.",
   nearby=["gurugram","noida","ghaziabad"]),
 dict(slug="gurugram", name="Gurugram", state="Haryana", sc="IN-HR", rto="HR 26",
   corridors=["NH 48 (Delhi–Jaipur)","Dwarka Expressway","KMP Expressway","Sohna Elevated Road"],
   areas=["DLF Phase 1-5","Sohna Road","Golf Course Road","Sector 56","Manesar","New Gurugram","Palam Vihar","Udyog Vihar","MG Road","Sushant Lok","Sector 14","Bhiwadi Road"],
   intro="Gurugram commuters cross NH 48 plazas daily, with Dwarka Expressway and KMP adding more tolled routes.",
   context="Gurugram's corporate commute and the Manesar industrial belt put enormous daily volume through NH 48. A low-balance tag at peak hour is an expensive mistake — we keep Gurugram tags topped up and KYC-clean.",
   nearby=["delhi","faridabad","noida"]),
 dict(slug="noida", name="Noida", state="Uttar Pradesh", sc="IN-UP", rto="UP 16",
   corridors=["Yamuna Expressway","Noida–Greater Noida Expressway","DND Flyway","Eastern Peripheral Expressway"],
   areas=["Sector 62","Sector 18","Sector 137","Greater Noida","Noida Extension","Sector 76","Sector 15","Sector 50","Jewar","Dadri","Sector 128","Knowledge Park"],
   intro="Noida sits on the Yamuna Expressway — one of India's most-used tolled corridors — plus the Noida–Greater Noida Expressway.",
   context="The Yamuna Expressway run to Agra and the upcoming Jewar airport corridor make Noida heavily toll-dependent. Long expressway tolls drain a tag fast, so balance checks before a trip save trouble.",
   nearby=["delhi","ghaziabad","agra"]),
 dict(slug="ghaziabad", name="Ghaziabad", state="Uttar Pradesh", sc="IN-UP", rto="UP 14",
   corridors=["Delhi–Meerut Expressway","NH 9","Eastern Peripheral Expressway","NH 34"],
   areas=["Indirapuram","Vaishali","Raj Nagar Extension","Kaushambi","Crossings Republik","Vasundhara","Loni","Modinagar","Sahibabad","Govindpuram","Mohan Nagar","NH 9 corridor"],
   intro="Ghaziabad is the Delhi–Meerut Expressway's home stretch, with NH 9 carrying constant commercial traffic.",
   context="Daily commuters between Meerut and Delhi pass tolled sections both ways, and the Eastern Peripheral Expressway moves freight around the capital. A working tag is a daily necessity here.",
   nearby=["delhi","noida","meerut"]),
 dict(slug="faridabad", name="Faridabad", state="Haryana", sc="IN-HR", rto="HR 51",
   corridors=["NH 19 (Delhi–Agra)","KMP Expressway","Faridabad–Noida–Ghaziabad (FNG)","Delhi–Mumbai Expressway"],
   areas=["Sector 15","NIT","Ballabgarh","Greater Faridabad","Sector 21","Neharpar","Old Faridabad","Sector 46","Palwal Road","Surajkund","Badkhal","Tigaon"],
   intro="Faridabad sits on NH 19 with the Delhi–Mumbai Expressway now running alongside.",
   context="Faridabad's industrial units and the Agra-bound traffic on NH 19 keep the plazas busy. The new Delhi–Mumbai Expressway has added a fast but fully tolled option south.",
   nearby=["delhi","gurugram","agra"]),
 dict(slug="bengaluru", name="Bengaluru", state="Karnataka", sc="IN-KA", rto="KA 01–KA 05, KA 41",
   corridors=["NH 44","NH 48","Bengaluru–Mysuru Expressway","NICE Road","NH 75"],
   areas=["Whitefield","Electronic City","Koramangala","Indiranagar","Hebbal","Yelahanka","Marathahalli","HSR Layout","Sarjapur Road","Jayanagar","Rajajinagar","Kengeri"],
   intro="Bengaluru is wrapped in tolled routes — NICE Road, the Mysuru Expressway and NH 44 north toward Hyderabad.",
   context="Electronic City's elevated expressway, the Mysuru Expressway weekend rush and constant NH 44 freight mean Bengaluru vehicles rack up toll transactions quickly. We issue and recharge tags for Karnataka vehicles remotely.",
   nearby=["hyderabad","chennai","coimbatore"]),
 dict(slug="hyderabad", name="Hyderabad", state="Telangana", sc="IN-TG", rto="TS 07, TS 09",
   corridors=["Outer Ring Road (ORR)","NH 44","NH 65","NH 163"],
   areas=["Gachibowli","Hitech City","Kukatpally","Banjara Hills","Jubilee Hills","Uppal","LB Nagar","Miyapur","Shamshabad","Kompally","Madhapur","Secunderabad"],
   intro="Hyderabad's 158 km Outer Ring Road is fully tolled, and NH 44 and NH 65 carry heavy freight through the city.",
   context="The ORR is the backbone of Hyderabad's commute, especially for the airport run from Shamshabad and the IT corridor at Gachibowli. Frequent ORR users burn through balance fast — regular top-ups avoid a blocked tag.",
   nearby=["bengaluru","solapur","visakhapatnam"]),
 dict(slug="chennai", name="Chennai", state="Tamil Nadu", sc="IN-TN", rto="TN 01–TN 14",
   corridors=["NH 48","NH 16","NH 32 (ECR)","Chennai Bypass"],
   areas=["OMR","Velachery","Anna Nagar","Adyar","T Nagar","Porur","Tambaram","Sholinganallur","Guindy","Ambattur","Perungudi","Chromepet"],
   intro="Chennai's OMR, ECR and the Bypass connect to NH 48 and NH 16, all tolled corridors.",
   context="The IT corridor on OMR and container movement from Chennai and Ennore ports keep the highways loaded. Commercial operators need the right axle class on every tag to avoid disputes at the plaza.",
   nearby=["bengaluru","coimbatore","visakhapatnam"]),
 dict(slug="coimbatore", name="Coimbatore", state="Tamil Nadu", sc="IN-TN", rto="TN 37, TN 38, TN 66",
   corridors=["NH 544 (Salem–Kochi)","NH 948","NH 81","Coimbatore Bypass"],
   areas=["RS Puram","Peelamedu","Saravanampatti","Gandhipuram","Singanallur","Ganapathy","Kuniyamuthur","Vadavalli","Sulur","Thudiyalur","Podanur","Ramanathapuram"],
   intro="Coimbatore sits on NH 544, the main Salem–Kochi corridor through the Western Ghats.",
   context="Coimbatore's engineering and textile industry runs constant freight to Kerala and Bengaluru, and the Palakkad Gap route is fully tolled. Fleet tags with clean statements matter for these operators.",
   nearby=["chennai","bengaluru","kochi"]),
 dict(slug="ahmedabad", name="Ahmedabad", state="Gujarat", sc="IN-GJ", rto="GJ 01, GJ 27",
   corridors=["NH 48","Ahmedabad–Vadodara Expressway","Delhi–Mumbai Expressway","NH 147"],
   areas=["SG Highway","Bopal","Satellite","Maninagar","Naranpura","Vastrapur","Chandkheda","Sanand","Prahlad Nagar","Thaltej","Nikol","Gota"],
   intro="Ahmedabad connects to the Vadodara Expressway and the new Delhi–Mumbai Expressway — both fully tolled.",
   context="Sanand's auto plants and the Mumbai-bound freight corridor put heavy commercial volume through Ahmedabad's plazas. The Delhi–Mumbai Expressway has made the northern run faster but entirely toll-based.",
   nearby=["vadodara","surat","rajkot"]),
 dict(slug="surat", name="Surat", state="Gujarat", sc="IN-GJ", rto="GJ 05",
   corridors=["NH 48","Delhi–Mumbai Expressway","Surat–Hazira Road","NH 53"],
   areas=["Adajan","Vesu","Pal","Katargam","Varachha","Athwa","Dumas Road","Udhna","Sachin","Rander","Piplod","Hazira"],
   intro="Surat sits on NH 48 midway between Mumbai and Ahmedabad, with the Delhi–Mumbai Expressway alongside.",
   context="Surat's textile and diamond trade moves goods constantly toward Mumbai, and the Hazira industrial belt adds heavy vehicle traffic. Toll spend here is a real line item for transporters.",
   nearby=["ahmedabad","vadodara","mumbai"]),
 dict(slug="vadodara", name="Vadodara", state="Gujarat", sc="IN-GJ", rto="GJ 06",
   corridors=["NH 48","Ahmedabad–Vadodara Expressway","Delhi–Mumbai Expressway","NH 64"],
   areas=["Alkapuri","Gotri","Waghodia Road","Manjalpur","Akota","Sama","Vasna","Karelibaug","Nizampura","Harni","Makarpura","Bhayli"],
   intro="Vadodara is the hinge of the Ahmedabad–Mumbai corridor, with the Expressway and NH 48 both tolled.",
   context="Vadodara's petrochemical belt at Jambusar and Dahej runs continuous tanker traffic, and the Delhi–Mumbai Expressway interchange has increased through-traffic sharply.",
   nearby=["ahmedabad","surat","rajkot"]),
 dict(slug="rajkot", name="Rajkot", state="Gujarat", sc="IN-GJ", rto="GJ 03",
   corridors=["NH 27","NH 8B","Rajkot–Ahmedabad Highway","Rajkot Bypass"],
   areas=["Kalawad Road","University Road","Gondal Road","Mavdi","Raiya Road","Morbi Road","Jamnagar Road","Kotecha Chowk","Aji Dam","Bhaktinagar","Amin Marg","Nana Mava"],
   intro="Rajkot anchors Saurashtra's road network on NH 27, the east–west corridor across Gujarat.",
   context="Rajkot's engineering units and Morbi's ceramic belt next door move enormous freight volumes toward Kandla and Mundra ports — nearly all of it on tolled highways.",
   nearby=["ahmedabad","vadodara","surat"]),
 dict(slug="jaipur", name="Jaipur", state="Rajasthan", sc="IN-RJ", rto="RJ 14",
   corridors=["NH 48 (Delhi–Jaipur)","Delhi–Mumbai Expressway","NH 21","Jaipur Ring Road"],
   areas=["Malviya Nagar","Vaishali Nagar","Mansarovar","C-Scheme","Jagatpura","Sitapura","Tonk Road","Ajmer Road","Jhotwara","Vidhyadhar Nagar","Sanganer","Bani Park"],
   intro="Jaipur sits on NH 48 to Delhi with the Delhi–Mumbai Expressway now passing nearby.",
   context="The Delhi–Jaipur run is one of India's busiest tolled stretches, carrying both tourist and freight traffic. Sitapura's industrial area adds commercial volume. A tag that fails on NH 48 costs you time you don't have.",
   nearby=["delhi","udaipur","jodhpur"]),
 dict(slug="jodhpur", name="Jodhpur", state="Rajasthan", sc="IN-RJ", rto="RJ 19",
   corridors=["NH 62","NH 25","Jodhpur–Jaipur Highway","NH 112"],
   areas=["Shastri Nagar","Ratanada","Sardarpura","Chopasni","Basni","Mandore","Pal Road","Boranada","Kudi","Banar","Jhalamand","Nandri"],
   intro="Jodhpur is western Rajasthan's road hub, connecting the Jaipur, Jaisalmer and Ahmedabad corridors.",
   context="Jodhpur's handicraft exports and the steady tourist movement to Jaisalmer keep highways busy, while the Basni and Boranada industrial areas run commercial fleets.",
   nearby=["jaipur","udaipur","ahmedabad"]),
 dict(slug="udaipur", name="Udaipur", state="Rajasthan", sc="IN-RJ", rto="RJ 27",
   corridors=["NH 48","NH 27","NH 58","Udaipur Bypass"],
   areas=["Hiran Magri","Sector 14","Fatehpura","Sukher","Bhuwana","Goverdhan Vilas","Ambamata","Savina","Pratap Nagar","Madri","Debari","Badgaon"],
   intro="Udaipur sits where NH 48 and NH 27 cross, on the main Mumbai–Delhi and Gujarat routes.",
   context="Tourist traffic into Udaipur is constant, and the marble and zinc industries at Debari and Rajsamand run heavy freight. Both meet at tolled highway junctions.",
   nearby=["jaipur","jodhpur","ahmedabad"]),
 dict(slug="lucknow", name="Lucknow", state="Uttar Pradesh", sc="IN-UP", rto="UP 32",
   corridors=["Agra–Lucknow Expressway","Purvanchal Expressway","NH 27","NH 30"],
   areas=["Gomti Nagar","Hazratganj","Aliganj","Indira Nagar","Alambagh","Rajajipuram","Chinhat","Jankipuram","Aashiyana","Vikas Nagar","Telibagh","Sushant Golf City"],
   intro="Lucknow anchors two of India's longest expressways — Agra–Lucknow and Purvanchal, both fully tolled.",
   context="The Agra–Lucknow Expressway made Delhi a single-day drive, and Purvanchal opened the eastern UP corridor. Expressway tolls are substantial, so a healthy balance before departure is essential.",
   nearby=["kanpur","varanasi","agra"]),
 dict(slug="kanpur", name="Kanpur", state="Uttar Pradesh", sc="IN-UP", rto="UP 78",
   corridors=["NH 19","NH 27","Lucknow–Kanpur Expressway","Kanpur Ring Road"],
   areas=["Swaroop Nagar","Kakadeo","Kalyanpur","Govind Nagar","Shyam Nagar","Panki","Barra","Kidwai Nagar","Civil Lines","Naubasta","Jajmau","Rawatpur"],
   intro="Kanpur sits on NH 19, the Delhi–Kolkata trunk route, with the new Lucknow expressway alongside.",
   context="Kanpur's leather and textile industry at Jajmau moves freight constantly along NH 19. For transporters, correct vehicle-class tagging and reconcilable statements are the difference between profit and dispute.",
   nearby=["lucknow","agra","varanasi"]),
 dict(slug="varanasi", name="Varanasi", state="Uttar Pradesh", sc="IN-UP", rto="UP 65",
   corridors=["Purvanchal Expressway","NH 19","NH 31","Varanasi Ring Road"],
   areas=["Sigra","Bhelupur","Lanka","Sarnath","Cantt","Mahmoorganj","Pandeypur","Chetganj","Shivpur","Ramnagar","Chandauli Road","Rathyatra"],
   intro="Varanasi is the eastern end of Purvanchal Expressway, with NH 19 and the Ring Road carrying pilgrim and freight traffic.",
   context="Continuous pilgrim movement plus the new expressway link to Lucknow make Varanasi's toll traffic heavy year-round, especially during festival seasons.",
   nearby=["lucknow","kanpur","patna"]),
 dict(slug="agra", name="Agra", state="Uttar Pradesh", sc="IN-UP", rto="UP 80",
   corridors=["Yamuna Expressway","Agra–Lucknow Expressway","NH 19","Agra Inner Ring Road"],
   areas=["Taj Ganj","Sikandra","Dayalbagh","Kamla Nagar","Shahganj","Fatehabad Road","Khandari","Bodla","Sadar Bazar","Trans Yamuna","Rakabganj","Balkeshwar"],
   intro="Agra sits between two major expressways — Yamuna to Delhi and Agra–Lucknow east — both fully tolled.",
   context="Tourist traffic to the Taj plus heavy NH 19 freight make Agra a constant toll city. The Yamuna Expressway toll is significant for a one-way run, so drivers check balance before setting off.",
   nearby=["noida","lucknow","kanpur"]),
 dict(slug="indore", name="Indore", state="Madhya Pradesh", sc="IN-MP", rto="MP 09",
   corridors=["NH 47","NH 52","Delhi–Mumbai Expressway","Indore Bypass"],
   areas=["Vijay Nagar","Palasia","Rau","Bhawarkuan","Sudama Nagar","Scheme 78","Bicholi","Mhow","Pithampur","Khajrana","Annapurna","Bengali Square"],
   intro="Indore connects to the Delhi–Mumbai Expressway and NH 47, making it a central-India freight hub.",
   context="Pithampur's industrial belt runs heavy commercial fleets, and the Delhi–Mumbai Expressway has drastically shortened the Mumbai run — entirely on toll. Fleet operators here need bulk issuance and central recharge.",
   nearby=["bhopal","ahmedabad","nagpur"]),
 dict(slug="bhopal", name="Bhopal", state="Madhya Pradesh", sc="IN-MP", rto="MP 04",
   corridors=["NH 46","NH 146","Bhopal–Indore Highway","Bhopal Bypass"],
   areas=["Arera Colony","MP Nagar","Kolar Road","Hoshangabad Road","Shahpura","Bairagarh","Ayodhya Bypass","Katara Hills","Govindpura","Awadhpuri","Lalghati","Misrod"],
   intro="Bhopal sits on the NH 46 corridor with steady traffic toward Indore, Jabalpur and Nagpur.",
   context="Government and industrial movement keeps Bhopal's highways busy, and the Indore corridor is one of MP's most-used tolled stretches.",
   nearby=["indore","nagpur","jaipur"]),
 dict(slug="kolkata", name="Kolkata", state="West Bengal", sc="IN-WB", rto="WB 01–WB 08",
   corridors=["NH 16","NH 12","NH 19","Kona Expressway"],
   areas=["Salt Lake","New Town","Behala","Howrah","Garia","Dumdum","Tollygunge","Rajarhat","Barasat","Jadavpur","Ballygunge","Baranagar"],
   intro="Kolkata connects to NH 16 toward Chennai and NH 19 toward Delhi, both major tolled trunk routes.",
   context="Haldia and Kolkata port traffic moves continuously along NH 16, and the Durgapur Expressway carries heavy freight west. Commercial operators need correct class tagging for multi-axle vehicles.",
   nearby=["bhubaneswar","patna","varanasi"]),
 dict(slug="patna", name="Patna", state="Bihar", sc="IN-BR", rto="BR 01",
   corridors=["NH 19","NH 22","NH 31","Patna–Buxar Highway"],
   areas=["Kankarbagh","Boring Road","Rajendra Nagar","Danapur","Patliputra","Bailey Road","Kadamkuan","Phulwari Sharif","Anisabad","Rajiv Nagar","Khagaul","Gandhi Maidan"],
   intro="Patna sits on NH 19 and NH 31, the main routes across Bihar toward UP and Jharkhand.",
   context="Patna's expanding road network and the Ganga bridge corridors have added tolled sections, with steady commercial movement toward Kolkata and Varanasi.",
   nearby=["varanasi","kolkata","lucknow"]),
 dict(slug="chandigarh", name="Chandigarh", state="Chandigarh", sc="IN-CH", rto="CH 01",
   corridors=["NH 5","NH 7","NH 152","Chandigarh–Delhi Highway"],
   areas=["Sector 17","Sector 35","Mohali","Panchkula","Zirakpur","Manimajra","Sector 43","Kharar","Dera Bassi","Sector 22","IT Park","Sector 70"],
   intro="Chandigarh is the gateway to Himachal and Punjab, with NH 5 and NH 7 carrying heavy tourist and freight traffic.",
   context="Weekend traffic to Shimla and Manali runs through tolled NH 5, and the Delhi corridor sees constant movement. Zirakpur and Kharar have become major transit points.",
   nearby=["ludhiana","delhi","jaipur"]),
 dict(slug="ludhiana", name="Ludhiana", state="Punjab", sc="IN-PB", rto="PB 10",
   corridors=["NH 44","NH 5","Ludhiana–Chandigarh Highway","Delhi–Amritsar–Katra Expressway"],
   areas=["Model Town","Sarabha Nagar","Dugri","Civil Lines","Jamalpur","Gill Road","Pakhowal Road","Ferozepur Road","Focal Point","Basti Jodhewal","Haibowal","Sahnewal"],
   intro="Ludhiana sits on NH 44, India's longest national highway, with the new Delhi–Amritsar–Katra Expressway alongside.",
   context="Ludhiana's hosiery and bicycle industry ships nationwide, putting large commercial fleets on tolled highways daily. Bulk tags and consolidated statements are the norm for these operators.",
   nearby=["chandigarh","delhi","jaipur"]),
 dict(slug="kochi", name="Kochi", state="Kerala", sc="IN-KL", rto="KL 07",
   corridors=["NH 66","NH 544","Kochi Bypass","Kochi–Munnar Road"],
   areas=["Kakkanad","Edappally","Vyttila","Palarivattom","Aluva","Tripunithura","Fort Kochi","Kalamassery","Maradu","Thrikkakara","Angamaly","Perumbavoor"],
   intro="Kochi connects NH 66 along the coast and NH 544 through the Palakkad Gap — both tolled corridors.",
   context="Cochin Port and the Vallarpadam terminal move container traffic constantly, and the Bengaluru and Coimbatore runs are fully tolled. Commercial operators here need accurate axle classification.",
   nearby=["coimbatore","bengaluru","chennai"]),
 dict(slug="visakhapatnam", name="Visakhapatnam", state="Andhra Pradesh", sc="IN-AP", rto="AP 31",
   corridors=["NH 16 (Chennai–Kolkata)","NH 516","Visakhapatnam Port Road","Anandapuram Bypass"],
   areas=["MVP Colony","Gajuwaka","Madhurawada","Dwaraka Nagar","Seethammadhara","Rushikonda","Anandapuram","Pendurthi","Bheemili","Kancharapalem","NAD","Sagar Nagar"],
   intro="Visakhapatnam sits on NH 16, the Chennai–Kolkata trunk route, with heavy port-bound freight.",
   context="Vizag Port and the steel plant generate constant commercial vehicle movement on NH 16. For fleets, correct vehicle class and clean toll statements are essential.",
   nearby=["hyderabad","bhubaneswar","chennai"]),
 dict(slug="bhubaneswar", name="Bhubaneswar", state="Odisha", sc="IN-OD", rto="OD 02",
   corridors=["NH 16","NH 55","Bhubaneswar–Puri Highway","Cuttack Ring Road"],
   areas=["Patia","Chandrasekharpur","Saheed Nagar","Khandagiri","Jaydev Vihar","Rasulgarh","Nayapalli","Kalinga Nagar","Baramunda","Sundarpada","Infocity","Old Town"],
   intro="Bhubaneswar sits on NH 16 with constant traffic between Kolkata and Visakhapatnam.",
   context="Paradip Port freight and the steady Puri pilgrim movement keep Odisha's tolled highways busy through the year.",
   nearby=["kolkata","visakhapatnam","patna"]),
 dict(slug="meerut", name="Meerut", state="Uttar Pradesh", sc="IN-UP", rto="UP 15",
   corridors=["Delhi–Meerut Expressway","NH 58","NH 34","Meerut Bypass"],
   areas=["Shastri Nagar","Ganga Nagar","Pallavpuram","Modipuram","Saket","Jagriti Vihar","Sadar Bazar","Partapur","Rohta Road","Kankerkhera","Baghpat Road","Delhi Road"],
   intro="Meerut is the eastern end of the Delhi–Meerut Expressway, one of NCR's busiest tolled routes.",
   context="Daily commuters to Delhi use the Expressway both ways, and Meerut's sports-goods and scissors industry ships nationwide. The Expressway toll adds up quickly for regular users.",
   nearby=["ghaziabad","delhi","noida"]),
 # ---- batch 2 ----
 dict(slug="sangli", name="Sangli", state="Maharashtra", sc="IN-MH", rto="MH 10",
   corridors=["NH 166","Pune–Bengaluru corridor","Sangli–Kolhapur Road"],
   areas=["Vishrambag","Miraj","Kupwad","Madhavnagar","Sangliwadi","Wanlesswadi","Shivajinagar","Gaon Bhag","Budhgaon","Ashta","Islampur","Timber Area"],
   intro="Sangli sits on NH 166 in the sugar and turmeric belt of western Maharashtra.",
   context="Sangli's sugar factories and its turmeric market move goods constantly toward Kolhapur, Pune and the Konkan ports — all along tolled highways.",
   nearby=["kolhapur","satara","pune"]),
 dict(slug="jalgaon", name="Jalgaon", state="Maharashtra", sc="IN-MH", rto="MH 19",
   corridors=["NH 53","Mumbai–Agra Highway","Jalgaon Bypass"],
   areas=["Ring Road","Shivaji Nagar","Mehrun","Pimprala","Ajanta Road","Khandesh Mill","Asoda","Bhusawal Road","MIDC","Nashik Road","Jilha Peth","Nehru Chowk"],
   intro="Jalgaon is on NH 53 in the Khandesh belt, with the Mumbai–Agra corridor running through.",
   context="India's banana capital ships enormous produce volumes, and Bhusawal's rail-freight hub next door keeps commercial vehicles on tolled routes daily.",
   nearby=["nashik","chhatrapati-sambhajinagar","nagpur"]),
 dict(slug="amravati", name="Amravati", state="Maharashtra", sc="IN-MH", rto="MH 27",
   corridors=["NH 53","Samruddhi Mahamarg","Amravati–Nagpur Highway"],
   areas=["Rajapeth","Camp","Badnera","Walgaon Road","Gadge Nagar","Dastur Nagar","Shegaon Road","Nawathe","MIDC","Ambapeth","Rukhmini Nagar","Kathora Road"],
   intro="Amravati is on NH 53 with Samruddhi Mahamarg passing close by, linking it to Nagpur and Mumbai.",
   context="Amravati's cotton trade and the textile park move freight steadily, and Samruddhi has cut the Mumbai run sharply — a fully tolled route worth having a working tag for.",
   nearby=["nagpur","akola","chhatrapati-sambhajinagar"]),
 dict(slug="akola", name="Akola", state="Maharashtra", sc="IN-MH", rto="MH 30",
   corridors=["NH 53","Akola–Khandwa Road","Akola Bypass"],
   areas=["Civil Lines","Ratanlal Plot","Tapdiya Nagar","Gorakshan Road","Khadan","Malkapur","Dabki Road","Old City","MIDC","Shivani","Balapur Road","Jathar Peth"],
   intro="Akola sits on NH 53 in the Vidarbha cotton belt, a steady freight corridor.",
   context="Akola's cotton ginning and pulse-processing units run commercial fleets year-round along NH 53 toward Nagpur and Jalgaon.",
   nearby=["amravati","nagpur","jalgaon"]),
 dict(slug="nanded", name="Nanded", state="Maharashtra", sc="IN-MH", rto="MH 26",
   corridors=["NH 161","Nanded–Latur Road","Nanded Bypass"],
   areas=["Vazirabad","CIDCO","Shivaji Nagar","Taroda","Degloor Naka","Workshop Corner","Anand Nagar","Sangvi","Itwara","Hingoli Road","Kautha","Asarjan"],
   intro="Nanded is a major pilgrim and trade centre in Marathwada, on the NH 161 corridor.",
   context="Constant pilgrim traffic to Hazur Sahib plus agricultural freight toward Latur and Hyderabad keeps Nanded's highways busy through the year.",
   nearby=["latur","chhatrapati-sambhajinagar","hyderabad"]),
 dict(slug="latur", name="Latur", state="Maharashtra", sc="IN-MH", rto="MH 24",
   corridors=["NH 361","Latur–Solapur Road","Latur–Nanded Highway"],
   areas=["Ausa Road","Barshi Road","Nanded Road","MIDC","Shivaji Chowk","Gandhi Chowk","Sai Nagar","Renapur","Harangul","Chakur","Udgir Road","Kavha"],
   intro="Latur anchors the Marathwada road network between Solapur, Nanded and Hyderabad.",
   context="Latur's edible-oil and pulse mills ship across the region, and the education hub draws heavy passenger movement — much of it over tolled sections.",
   nearby=["nanded","solapur","chhatrapati-sambhajinagar"]),
 dict(slug="dhule", name="Dhule", state="Maharashtra", sc="IN-MH", rto="MH 18",
   corridors=["NH 52","NH 53","Mumbai–Agra Highway"],
   areas=["Deopur","Avdhan","Sakri Road","Agra Road","Mohadi","Nakane Road","Malegaon Road","Songir","Shirpur Road","Devpur","Chalisgaon Road","Vadjai"],
   intro="Dhule is where the Mumbai–Agra and Surat–Nagpur corridors cross — a genuine freight junction.",
   context="As a crossing point for two major national highways, Dhule sees heavy long-haul truck movement in every direction, nearly all of it tolled.",
   nearby=["nashik","jalgaon","surat"]),
 dict(slug="ratnagiri", name="Ratnagiri", state="Maharashtra", sc="IN-MH", rto="MH 08",
   corridors=["NH 66 (Mumbai–Goa)","Ratnagiri–Kolhapur Road","Konkan coastal corridor"],
   areas=["Maruti Mandir","Nachane","Kuvarbav","MIDC Mirjole","Shivaji Nagar","Pawas","Ganpatipule Road","Kolhapur Road","Bhatye","Zadgaon","Salvi Stop","Sakharpa"],
   intro="Ratnagiri sits on NH 66, the Mumbai–Goa coastal highway that is progressively tolled.",
   context="Konkan traffic peaks around Ganpati and holiday seasons, and Ratnagiri's mango and fisheries trade moves produce to Mumbai constantly along NH 66.",
   nearby=["kolhapur","mumbai","satara"]),
 dict(slug="prayagraj", name="Prayagraj", state="Uttar Pradesh", sc="IN-UP", rto="UP 70",
   corridors=["NH 19","Ganga Expressway","Purvanchal Expressway link","Prayagraj Bypass"],
   areas=["Civil Lines","Jhunsi","Naini","Georgetown","Katra","Rajapur","Dhoomanganj","Phaphamau","Teliarganj","Allahpur","Kydganj","Bamrauli"],
   intro="Prayagraj sits on NH 19 with the Ganga Expressway now linking it toward Meerut.",
   context="Kumbh and Magh Mela traffic brings enormous seasonal vehicle volume, and NH 19 carries steady freight between Delhi and Kolkata year-round.",
   nearby=["varanasi","kanpur","lucknow"]),
 dict(slug="gorakhpur", name="Gorakhpur", state="Uttar Pradesh", sc="IN-UP", rto="UP 53",
   corridors=["Gorakhpur Link Expressway","NH 27","NH 24","Gorakhpur Bypass"],
   areas=["Golghar","Mohaddipur","Betiahata","Rustampur","Taramandal","Medical Road","Bargadwa","Gorakhnath","Asuran","Shahpur","Padri Bazar","Kunraghat"],
   intro="Gorakhpur connects to the Purvanchal Expressway through the Gorakhpur Link Expressway.",
   context="The Link Expressway put Lucknow within a fast tolled run, and Gorakhpur's position near the Nepal border keeps cross-border trade traffic steady.",
   nearby=["varanasi","lucknow","patna"]),
 dict(slug="bareilly", name="Bareilly", state="Uttar Pradesh", sc="IN-UP", rto="UP 25",
   corridors=["NH 30","NH 24 (Delhi–Lucknow)","Bareilly Bypass"],
   areas=["Civil Lines","Rampur Garden","Izatnagar","Subhash Nagar","Rajendra Nagar","Cantt","Pilibhit Road","Badaun Road","Karamchari Nagar","Nainital Road","Faridpur","Deenanath"],
   intro="Bareilly lies on the Delhi–Lucknow corridor, one of UP's busiest tolled routes.",
   context="Traffic to Uttarakhand's hills passes through Bareilly, and the city's furniture and zari trade adds constant commercial movement.",
   nearby=["moradabad","lucknow","meerut"]),
 dict(slug="aligarh", name="Aligarh", state="Uttar Pradesh", sc="IN-UP", rto="UP 81",
   corridors=["Yamuna Expressway","NH 34","NH 91","Aligarh Bypass"],
   areas=["Civil Lines","Ramghat Road","Marris Road","Quarsi","Sasni Gate","Dhaurra","Jamalpur","Anoopshahr Road","Gandhi Park","Medical Road","Khair Road","Talespur"],
   intro="Aligarh sits close to the Yamuna Expressway with NH 34 and NH 91 running through.",
   context="Aligarh's lock and hardware industry ships nationwide, and Yamuna Expressway access makes the Delhi and Agra runs quick but fully tolled.",
   nearby=["agra","noida","mathura"]),
 dict(slug="moradabad", name="Moradabad", state="Uttar Pradesh", sc="IN-UP", rto="UP 21",
   corridors=["NH 9","Delhi–Moradabad Highway","Moradabad Bypass"],
   areas=["Civil Lines","Buddhi Vihar","Majhola","Kanth Road","Delhi Road","Ram Ganga Vihar","Lajpat Nagar","Katghar","Mansarovar","Deen Dayal Nagar","Harthala","Sambhal Road"],
   intro="Moradabad is on NH 9, the main Delhi–Lucknow route through western UP.",
   context="The brassware export industry moves containers to Delhi's airports and ports continuously, all along the tolled NH 9 corridor.",
   nearby=["ghaziabad","bareilly","meerut"]),
 dict(slug="mathura", name="Mathura", state="Uttar Pradesh", sc="IN-UP", rto="UP 85",
   corridors=["Yamuna Expressway","NH 19","Mathura–Bharatpur Road"],
   areas=["Vrindavan","Govardhan","Krishna Nagar","Masani","Chhata","Refinery Nagar","Gaushala Road","Bhuteshwar","Radha Kund","Jait","Farah","Dampier Nagar"],
   intro="Mathura sits between the Yamuna Expressway and NH 19, both fully tolled.",
   context="Pilgrim traffic to Vrindavan and Govardhan is constant and peaks sharply at festivals, while the refinery drives heavy tanker movement.",
   nearby=["agra","aligarh","noida"]),
 dict(slug="gandhinagar", name="Gandhinagar", state="Gujarat", sc="IN-GJ", rto="GJ 18",
   corridors=["NH 48","NH 147","Ahmedabad–Gandhinagar corridor"],
   areas=["Sector 21","Infocity","Kudasan","Sargasan","Randesan","GIFT City","Adalaj","Pethapur","Raysan","Chiloda","Vavol","Sector 7"],
   intro="Gandhinagar connects straight into Ahmedabad's expressway network via NH 147.",
   context="GIFT City's growth and daily government and IT commuting between the twin cities put steady volume through the tolled corridors.",
   nearby=["ahmedabad","vadodara","rajkot"]),
 dict(slug="bhavnagar", name="Bhavnagar", state="Gujarat", sc="IN-GJ", rto="GJ 04",
   corridors=["NH 51","Bhavnagar–Ahmedabad Highway","Bhavnagar Port Road"],
   areas=["Waghawadi Road","Kalanala","Ghogha Circle","Subhashnagar","Chitra","Sidsar","Nari","Ruvapari","Talaja Road","Vidhyanagar","Akwada","Bortalav"],
   intro="Bhavnagar links Saurashtra to Ahmedabad along NH 51, with port and shipbreaking traffic.",
   context="The Alang shipbreaking yard nearby generates enormous heavy-vehicle movement, and the Ro-Ro ferry has changed how freight crosses the Gulf of Khambhat.",
   nearby=["rajkot","ahmedabad","vadodara"]),
 dict(slug="jamnagar", name="Jamnagar", state="Gujarat", sc="IN-GJ", rto="GJ 10",
   corridors=["NH 27","Jamnagar–Rajkot Highway","Refinery corridor"],
   areas=["Park Colony","Indira Marg","Patel Colony","Digjam Circle","Bedi","Khambhalia Road","Lalpur","Dared","Hapa","Ranjit Sagar","Gulabnagar","Summair Club Road"],
   intro="Jamnagar sits on NH 27, feeding one of the world's largest refinery complexes.",
   context="Refinery and brass-parts freight keeps NH 27 loaded with tankers and trucks, making correct commercial vehicle classification essential for operators here.",
   nearby=["rajkot","bhavnagar","ahmedabad"]),
 dict(slug="kota", name="Kota", state="Rajasthan", sc="IN-RJ", rto="RJ 20",
   corridors=["Delhi–Mumbai Expressway","NH 52","NH 27","Kota Bypass"],
   areas=["Vigyan Nagar","Talwandi","Mahaveer Nagar","Rangbari","Dadabari","Borkhera","Jhalawar Road","Kunhari","Nayapura","Gumanpura","Anantpura","Baran Road"],
   intro="Kota sits directly on the Delhi–Mumbai Expressway, India's newest and longest tolled corridor.",
   context="The coaching-hub traffic brings constant passenger movement, while the Expressway has made Kota a major stop on the Delhi–Mumbai freight run.",
   nearby=["jaipur","udaipur","indore"]),
 dict(slug="ajmer", name="Ajmer", state="Rajasthan", sc="IN-RJ", rto="RJ 01",
   corridors=["NH 48","NH 58","Ajmer–Jaipur Highway"],
   areas=["Vaishali Nagar","Panchsheel","Adarsh Nagar","Foy Sagar Road","Pushkar Road","Makarwali","Beawar Road","Kotra","Naya Bazar","Ramganj","Alwar Gate","Civil Lines"],
   intro="Ajmer lies on NH 48 between Jaipur and the Gujarat corridor.",
   context="Pilgrim traffic to the Dargah and Pushkar is heavy and seasonal, layered on top of steady NH 48 freight toward Ahmedabad.",
   nearby=["jaipur","jodhpur","udaipur"]),
 dict(slug="mysuru", name="Mysuru", state="Karnataka", sc="IN-KA", rto="KA 09",
   corridors=["Bengaluru–Mysuru Expressway","NH 275","NH 766","Mysuru Ring Road"],
   areas=["Vijayanagar","Kuvempunagar","Hebbal","Gokulam","JP Nagar","Bogadi","Hootagalli","Srirampura","Yadavagiri","Nanjangud Road","Metagalli","Chamundi Hill Road"],
   intro="Mysuru is the far end of the Bengaluru–Mysuru Expressway, a fully tolled ten-lane corridor.",
   context="The Expressway turned the Bengaluru run into a short tolled drive, and weekend tourist traffic to Mysuru and Coorg is now very heavy.",
   nearby=["bengaluru","mangaluru","coimbatore"]),
 dict(slug="mangaluru", name="Mangaluru", state="Karnataka", sc="IN-KA", rto="KA 19",
   corridors=["NH 66","NH 75","NH 169","Mangaluru Port Road"],
   areas=["Kadri","Bejai","Kankanady","Surathkal","Mangaladevi","Bunder","Ullal","Derebail","Bondel","Panambur","Thokkottu","Kavoor"],
   intro="Mangaluru sits where NH 66 and NH 75 meet, serving New Mangalore Port.",
   context="Port container traffic and the Ghats climb to Bengaluru put heavy commercial volume through Mangaluru's tolled sections year-round.",
   nearby=["mysuru","kochi","bengaluru"]),
 dict(slug="hubballi", name="Hubballi", state="Karnataka", sc="IN-KA", rto="KA 25",
   corridors=["NH 48","NH 63","Hubballi–Dharwad corridor"],
   areas=["Vidyanagar","Gokul Road","Keshwapur","Unkal","Navanagar","Old Hubli","Tarihal","Gadag Road","Dharwad Road","Akshay Colony","Rayapur","Bengeri"],
   intro="Hubballi sits on NH 48, the Mumbai–Bengaluru artery through north Karnataka.",
   context="Hubballi-Dharwad is north Karnataka's commercial hub, with steady long-haul freight in both directions along NH 48.",
   nearby=["bengaluru","kolhapur","mangaluru"]),
 dict(slug="madurai", name="Madurai", state="Tamil Nadu", sc="IN-TN", rto="TN 58",
   corridors=["NH 44","NH 38","NH 85","Madurai Ring Road"],
   areas=["Anna Nagar","KK Nagar","Villapuram","Thirunagar","Mattuthavani","Tallakulam","Othakadai","Sellur","Avaniyapuram","Vilangudi","Samayanallur","Kochadai"],
   intro="Madurai sits on NH 44, India's longest highway, at the centre of southern Tamil Nadu.",
   context="Temple tourism brings constant passenger traffic, and Madurai is the distribution hub for the southern districts — both moving over tolled highways.",
   nearby=["tiruchirappalli","coimbatore","chennai"]),
 dict(slug="tiruchirappalli", name="Tiruchirappalli", state="Tamil Nadu", sc="IN-TN", rto="TN 45",
   corridors=["NH 38","NH 83","NH 81","Trichy Bypass"],
   areas=["Srirangam","Thillai Nagar","Woraiyur","KK Nagar","Cantonment","Ariyamangalam","Thiruverumbur","Manachanallur","Somarasampettai","Crawford","Palakkarai","Navalpattu"],
   intro="Tiruchirappalli is central Tamil Nadu's road junction, linking Chennai, Madurai and Coimbatore.",
   context="BHEL's heavy engineering plant moves oversized loads, and Trichy's position as a junction means constant through-freight on tolled routes.",
   nearby=["madurai","chennai","coimbatore"]),
 dict(slug="salem", name="Salem", state="Tamil Nadu", sc="IN-TN", rto="TN 30",
   corridors=["NH 44","NH 544","NH 79","Salem Bypass"],
   areas=["Fairlands","Hasthampatti","Ammapet","Suramangalam","Kondalampatti","Alagapuram","Shevapet","Attur Road","Omalur Road","Steel Plant","Karuppur","Gorimedu"],
   intro="Salem sits where NH 44 and NH 544 cross, a major junction in western Tamil Nadu.",
   context="Salem's steel plant and sago trade generate heavy commercial movement, and the junction position means through-traffic from three directions.",
   nearby=["coimbatore","tiruchirappalli","bengaluru"]),
 dict(slug="vijayawada", name="Vijayawada", state="Andhra Pradesh", sc="IN-AP", rto="AP 16",
   corridors=["NH 16","NH 65","Vijayawada Bypass","Machilipatnam Road"],
   areas=["Benz Circle","Governorpet","Patamata","Gunadala","Bhavanipuram","Auto Nagar","Ramavarappadu","Kanuru","Poranki","Enikepadu","Gollapudi","Mangalagiri"],
   intro="Vijayawada is where NH 16 and NH 65 cross — one of south India's busiest road junctions.",
   context="As the freight gateway between Chennai, Kolkata and Hyderabad, Vijayawada sees continuous commercial traffic through tolled plazas in every direction.",
   nearby=["guntur","visakhapatnam","hyderabad"]),
 dict(slug="guntur", name="Guntur", state="Andhra Pradesh", sc="IN-AP", rto="AP 07",
   corridors=["NH 16","NH 544D","Guntur–Vijayawada corridor"],
   areas=["Brodipet","Arundelpet","Lakshmipuram","Gorantla","Nallapadu","Pattabhipuram","Chandramouli Nagar","Etukuru","Amaravati Road","Kothapet","Sangadigunta","Perecherla"],
   intro="Guntur sits on NH 16 next to the Amaravati capital region.",
   context="Guntur's chilli and tobacco markets are among India's largest, moving produce nationwide along tolled highways.",
   nearby=["vijayawada","visakhapatnam","hyderabad"]),
 dict(slug="warangal", name="Warangal", state="Telangana", sc="IN-TS", rto="TS 03",
   corridors=["NH 163","NH 563","Warangal–Hyderabad Highway"],
   areas=["Hanamkonda","Kazipet","Subedari","Mattewada","Nakkalagutta","Girmajipet","Hunter Road","Waddepally","Madikonda","Elukatta","Kothawada","Bheemaram"],
   intro="Warangal connects to Hyderabad along NH 163, a steady commercial corridor.",
   context="Warangal's granite and textile trade ships toward Hyderabad and the ports, keeping NH 163 busy with commercial vehicles.",
   nearby=["hyderabad","vijayawada","nagpur"]),
 dict(slug="thiruvananthapuram", name="Thiruvananthapuram", state="Kerala", sc="IN-KL", rto="KL 01",
   corridors=["NH 66","NH 744","Outer Ring Road corridor"],
   areas=["Kowdiar","Pattom","Vazhuthacaud","Kazhakkoottam","Technopark","Sreekariyam","Vattiyoorkavu","Peroorkada","Nemom","Balaramapuram","Kesavadasapuram","Attingal"],
   intro="Thiruvananthapuram sits at the southern end of NH 66, Kerala's coastal artery.",
   context="Technopark commuting and the Vizhinjam port project have increased traffic sharply, with NH 66's tolled sections carrying most of it.",
   nearby=["kochi","kozhikode","coimbatore"]),
 dict(slug="kozhikode", name="Kozhikode", state="Kerala", sc="IN-KL", rto="KL 11",
   corridors=["NH 66","NH 766","Kozhikode Bypass"],
   areas=["Kottooli","Vellimadukunnu","Nadakkavu","Chevayur","Mavoor Road","Beypore","Feroke","Ramanattukara","Thondayad","Pantheeramkavu","Mankavu","Karaparamba"],
   intro="Kozhikode sits on NH 66 with NH 766 climbing east toward Mysuru and Bengaluru.",
   context="Malabar's timber and spice trade plus the Ghats route to Karnataka mean steady commercial traffic on tolled highway sections.",
   nearby=["kochi","thiruvananthapuram","mysuru"]),
 dict(slug="gwalior", name="Gwalior", state="Madhya Pradesh", sc="IN-MP", rto="MP 07",
   corridors=["NH 44","NH 46","Gwalior Bypass"],
   areas=["City Centre","Thatipur","Morar","Lashkar","Gola Ka Mandir","DD Nagar","Bahodapur","Maharajpura","Hazira","Sithouli","Jhansi Road","Airport Road"],
   intro="Gwalior sits on NH 44, the main Delhi–Chennai trunk route.",
   context="Gwalior's position on NH 44 means continuous north–south freight, and it is the gateway between the NCR and central India.",
   nearby=["agra","bhopal","indore"]),
 dict(slug="jabalpur", name="Jabalpur", state="Madhya Pradesh", sc="IN-MP", rto="MP 20",
   corridors=["NH 30","NH 34","Jabalpur Bypass"],
   areas=["Napier Town","Wright Town","Vijay Nagar","Adhartal","Ranjhi","Gorakhpur","Madan Mahal","Sadar","Tilhari","Katanga","Garha","Bilhari"],
   intro="Jabalpur sits where NH 30 and NH 34 meet in central Madhya Pradesh.",
   context="Defence establishments and the limestone and mineral trade keep Jabalpur's highways loaded with commercial vehicles.",
   nearby=["bhopal","nagpur","gwalior"]),
 dict(slug="amritsar", name="Amritsar", state="Punjab", sc="IN-PB", rto="PB 02",
   corridors=["NH 3","Delhi–Amritsar–Katra Expressway","Amritsar–Jalandhar Highway"],
   areas=["Ranjit Avenue","Lawrence Road","Majitha Road","Green Avenue","Batala Road","Golden Avenue","Mall Road","Chheharta","Verka","Tarn Taran Road","Gumtala","Islamabad"],
   intro="Amritsar is the western end of the Delhi–Amritsar–Katra Expressway.",
   context="Pilgrim traffic to the Golden Temple is continuous, and the Attari border trade route adds commercial movement — the new Expressway is fully tolled.",
   nearby=["jalandhar","ludhiana","chandigarh"]),
 dict(slug="jalandhar", name="Jalandhar", state="Punjab", sc="IN-PB", rto="PB 08",
   corridors=["NH 44","Delhi–Amritsar–Katra Expressway","Jalandhar Bypass"],
   areas=["Model Town","Urban Estate","Cantt","Nakodar Road","Kapurthala Road","Basti Bawa Khel","Guru Nanak Pura","Rama Mandi","Lamba Pind","Adarsh Nagar","Maqsudan","Phagwara Road"],
   intro="Jalandhar sits on NH 44 between Ludhiana and Amritsar.",
   context="Jalandhar's sports-goods and hand-tools industry exports nationwide, keeping large commercial fleets on the tolled NH 44 corridor.",
   nearby=["ludhiana","amritsar","chandigarh"]),
 dict(slug="panipat", name="Panipat", state="Haryana", sc="IN-HR", rto="HR 06",
   corridors=["NH 44","Eastern Peripheral Expressway","Panipat Bypass"],
   areas=["Model Town","Sector 11","Sector 25","Assandh Road","GT Road","Babail","Sanoli Road","Ugra Kheri","Bapoli","Israna","Refinery Township","Huda"],
   intro="Panipat sits on NH 44, the busiest stretch of highway out of Delhi.",
   context="The refinery and Panipat's textile and handloom export trade generate constant heavy-vehicle traffic on the tolled NH 44 corridor.",
   nearby=["karnal","delhi","chandigarh"]),
 dict(slug="karnal", name="Karnal", state="Haryana", sc="IN-HR", rto="HR 05",
   corridors=["NH 44","Karnal Bypass","Karnal–Meerut Road"],
   areas=["Sector 12","Model Town","Kunjpura Road","Ram Nagar","Sector 6","Nilokheri","Gharaunda","Indri","Assandh","Taraori","Mughal Canal","Sector 32"],
   intro="Karnal lies on NH 44 midway between Delhi and Chandigarh.",
   context="Karnal is a constant stop on the Delhi–Chandigarh run, and its rice-milling belt ships basmati nationwide over tolled routes.",
   nearby=["panipat","chandigarh","delhi"]),
 dict(slug="dehradun", name="Dehradun", state="Uttarakhand", sc="IN-UT", rto="UK 07",
   corridors=["Delhi–Dehradun Expressway","NH 7","NH 307","Dehradun–Haridwar Road"],
   areas=["Rajpur Road","Clement Town","Sahastradhara Road","Prem Nagar","Patel Nagar","Vasant Vihar","Balliwala","Doiwala","Selaqui","Mussoorie Road","Race Course","Jakhan"],
   intro="Dehradun is the terminus of the Delhi–Dehradun Expressway, a fully tolled corridor.",
   context="The Expressway cut the Delhi run dramatically, and tourist traffic to Mussoorie and the Char Dham route makes Dehradun a constant transit point.",
   nearby=["meerut","ghaziabad","chandigarh"]),
 dict(slug="ranchi", name="Ranchi", state="Jharkhand", sc="IN-JH", rto="JH 01",
   corridors=["NH 33","NH 20","NH 75","Ranchi Ring Road"],
   areas=["Lalpur","Kanke","Hinoo","Doranda","Harmu","Ratu Road","Bariatu","Namkum","Dhurwa","Argora","Kokar","Booty More"],
   intro="Ranchi sits on NH 33 with the Ring Road carrying mineral freight around the city.",
   context="Jharkhand's mining and steel belt moves enormous tonnage by road, so commercial vehicle class accuracy and clean statements matter for operators here.",
   nearby=["patna","kolkata","raipur"]),
 dict(slug="raipur", name="Raipur", state="Chhattisgarh", sc="IN-CG", rto="CG 04",
   corridors=["NH 30","NH 53","NH 130","Raipur Bypass"],
   areas=["Shankar Nagar","Devendra Nagar","Telibandha","Pandri","Kabir Nagar","Bhilai Road","Mowa","Amanaka","Tatibandh","Khamhardih","Gudhiyari","Naya Raipur"],
   intro="Raipur sits where NH 30 and NH 53 cross, at the centre of India's steel belt.",
   context="Bhilai's steel plant and the surrounding coal and iron-ore movement make Raipur one of India's heaviest commercial-freight corridors.",
   nearby=["nagpur","bhubaneswar","ranchi"]),
 dict(slug="siliguri", name="Siliguri", state="West Bengal", sc="IN-WB", rto="WB 73",
   corridors=["NH 27","NH 10","NH 31","Siliguri Corridor"],
   areas=["Sevoke Road","Hakimpara","Pradhan Nagar","Matigara","Bagdogra","Salugara","Champasari","Dabgram","Naxalbari","Phansidewa","Uttorayon","Ashighar"],
   intro="Siliguri is the corridor linking the North-East to the rest of India.",
   context="Every road shipment to the North-East and the Sikkim and Darjeeling hill routes passes through Siliguri, making it one of India's most strategic freight junctions.",
   nearby=["kolkata","guwahati","patna"]),
 dict(slug="guwahati", name="Guwahati", state="Assam", sc="IN-AS", rto="AS 01",
   corridors=["NH 27","NH 17","NH 37","Guwahati Bypass"],
   areas=["Dispur","Zoo Road","Beltola","Ganeshguri","Six Mile","Maligaon","Jalukbari","Chandmari","Hatigaon","Panbazar","Khanapara","Azara"],
   intro="Guwahati is the gateway to the North-East, sitting on NH 27 with the Brahmaputra bridges.",
   context="All road freight into the North-Eastern states funnels through Guwahati, so commercial operators here run constantly on tolled national highways.",
   nearby=["siliguri","kolkata","patna"]),
]

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <script>document.documentElement.className+=" js";</script>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <meta name="description" content="{desc}">
    <meta name="robots" content="index, follow, max-image-preview:large">
    <meta name="geo.region" content="{sc}">
    <meta name="geo.placename" content="{name}, {state}">
    <meta name="theme-color" content="#10202B">
    <link rel="canonical" href="https://fasttagservice.in/cities/fastag-{slug}.html">
    <meta property="og:type" content="website">
    <meta property="og:title" content="{title}">
    <meta property="og:description" content="Every FASTag service in {name} — new tag, recharge, KYC, replacement, status check and e-challan help.">
    <meta property="og:image" content="https://fasttagservice.in/assets/images/og-image.png">
    <meta property="og:url" content="https://fasttagservice.in/cities/fastag-{slug}.html">
    <meta property="og:site_name" content="FASTag Service">
    <meta property="og:locale" content="en_IN">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{title}">
    <meta name="twitter:description" content="Every FASTag service in {name} — new tag, recharge, KYC, replacement, status check and e-challan help.">
    <meta name="twitter:image" content="https://fasttagservice.in/assets/images/og-image.png">
    <link rel="alternate" hreflang="en-IN" href="https://fasttagservice.in/cities/fastag-{slug}.html">
    <link rel="icon" href="/favicon.ico" sizes="32x32">
    <link rel="icon" type="image/svg+xml" href="/assets/images/logo.svg">
    <link rel="apple-touch-icon" href="/assets/images/apple-touch-icon.png">
    <link rel="preload" href="/assets/fonts/plus-jakarta-sans-latin.woff2" as="font" type="font/woff2" crossorigin>
    <link rel="stylesheet" href="/assets/css/fonts.css">
    <link rel="stylesheet" href="/assets/css/style.css">
    <link rel="stylesheet" href="/assets/css/subpage.css">
    <script type="application/ld+json">
    {{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
      {{"@type":"ListItem","position":1,"name":"Home","item":"https://fasttagservice.in/"}},
      {{"@type":"ListItem","position":2,"name":"Cities","item":"https://fasttagservice.in/cities/"}},
      {{"@type":"ListItem","position":3,"name":"FASTag in {name}","item":"https://fasttagservice.in/cities/fastag-{slug}.html"}}]}}
    </script>
    <script type="application/ld+json">
    {{"@context":"https://schema.org","@type":"Service","name":"FASTag service in {name}",
      "serviceType":"FASTag issuance, recharge, KYC, status check and e-challan assistance",
      "provider":{provider_ld},
      "areaServed":{{"@type":"City","name":"{name}","containedInPlace":{{"@type":"State","name":"{state}"}}}}}}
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
        <a href="../index.html" class="brand" aria-label="FASTag Service home">
            <img src="/assets/images/logo.svg" alt="FASTag Service logo" width="36" height="36">
            <span><span class="bt">FASTag<span class="in">Service</span></span><span class="bs">Issue · Recharge · KYC</span></span>
        </a>
        <ul class="nav-menu" id="navMenu">
            <li><a href="../index.html">Home</a></li>
            <li><a href="../index.html#services">Services</a></li>
            <!-- Cities nav link hidden at the owner's request; remove this wrapper to restore. -->
            
            <li><a href="/banks/">Banks</a></li>
            <li><a href="../blog/index.html">Guides</a></li>
            <li><a href="../index.html#contact" class="nav-cta">Get FASTag</a></li>
        </ul>
        <button class="hamburger" id="hamburger" aria-label="Menu"><span></span><span></span><span></span></button>
    </div>
</nav>

<header class="subhero">
    <div class="container">
        <div class="crumb"><a href="../index.html">Home</a> / <a href="index.html">Cities</a> / {name}</div>
        <div class="ic-lg"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-pin"/></svg></div>
        <h1>FASTag service in {name}</h1>
        <p>{intro}</p>
        <div class="hero-ctas">
            <a href="https://wa.me/{wa}?text=Hi%2C%20I%20need%20FASTag%20service%20in%20{name_url}" class="btn btn-wa"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-whatsapp"/></svg> WhatsApp us</a>
            <a href="tel:+{wa}" class="btn btn-ghost"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-phone"/></svg> {phone_d}</a>
        </div>
    </div>
</header>

<section class="section">
    <div class="container layout">
        <div class="prose">
            <h2>Why FASTag matters in {name}</h2>
            <p>{context}</p>

            <h2>Toll corridors around {name}</h2>
            <p>{corridor_lead}</p>
            <ul class="ticks">
{corridor_li}
            </ul>

            <h2>Every FASTag service, for {name} vehicles</h2>
            <p>{services_lead}</p>
            <ul class="ticks">
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <a href="../services/new-fastag.html"><strong>New FASTag</strong></a> — cars, SUVs, trucks and buses, any bank</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <a href="../services/fastag-recharge.html"><strong>Instant recharge</strong></a> — any issuer, in minutes</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <a href="../services/fastag-kyc-update.html"><strong>KYC &amp; re-KYC</strong></a> — keep the tag active</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <a href="../services/fastag-replacement.html"><strong>Replacement &amp; blacklist removal</strong></a></li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <a href="../services/fastag-status-check.html"><strong>Status &amp; balance check</strong></a></li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <a href="../services/e-challan.html"><strong>E-challan check</strong></a> — pending challans on your vehicle</li>
            </ul>

<!-- HIDDEN 2026-10-29: "Areas we cover" block, hidden at the owner's request.
     Kept here rather than deleted so it can be restored by removing this
     comment wrapper. A comment is genuinely not rendered and not crawled,
     unlike CSS-hiding a block of local keywords, which is a cloaking pattern.
            <h2>Areas we cover in {name}</h2>
            <p>{areas_lead}</p>
            <div class="area-grid">
{area_chips}
            </div>
            <p>{areas_para}</p>
-->

            <p>Outside {name}? We cover the rest of the state too — see <a href="{state_href}">FASTag service across {state}</a>, or browse <a href="index.html">every city we serve</a>.</p>

            <h2>{name} vehicle registration &amp; tag class</h2>
            <p>{class_para}</p>

{plaza_block}{extra_block}
            <div class="callout">{callout}</div>
        </div>

        <aside class="aside">
            <div class="acard">
                <h3>FASTag in {name}</h3>
                <p style="margin-top:8px">Send your vehicle number and what you need — new tag, recharge, KYC or a challan check. We'll reply with the next step.</p>
                <a href="https://wa.me/{wa}?text=Hi%2C%20I%20need%20FASTag%20service%20in%20{name_url}" class="btn btn-wa"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-whatsapp"/></svg> WhatsApp us</a>
                <a href="../index.html#contact" class="btn btn-outline">Request a callback</a>
            </div>
            <div class="acard dark">
                <h3>Why us</h3>
                <ul class="alist" style="margin-top:10px">
{why_us_li}
                </ul>
            </div>
        </aside>
    </div>
</section>

{faq_block}
<!-- HIDDEN 2026-10-29: the "FASTag in nearby cities" section was removed at the
     owner's request. It could not be comment-wrapped (its style attribute contains
     var(--bg-2), and "--" is illegal inside an HTML comment), so it was deleted.
     Restore it from git history if it is wanted back. NOTE: this was the internal
     linking backbone between city pages -- inbound links per city drop from a
     median of 10 to 4. NEARBY/_build_nearby() above is left in place so the data
     survives; only the rendering is gone. -->

<footer class="footer">
    <div class="container">
        <div class="footer-grid">
            <div class="footer-brand">
                <a href="../index.html" class="brand"><img src="/assets/images/logo.svg" alt="FASTag Service" width="42" height="42"><span><span class="bt">FASTag<span class="in" style="color:var(--accent)">Service</span></span><span class="bs">Issue · Recharge · KYC</span></span></a>
                <p>Your one-stop FASTag partner — new tags, recharge, KYC, replacement, status checks and e-challan help for every vehicle, across India.</p>
                <div class="socials"><a href="https://wa.me/{wa}" aria-label="WhatsApp"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-whatsapp"/></svg></a><a href="tel:+{wa}" aria-label="Call"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-phone"/></svg></a></div>
            </div>
            <div><h3>Services</h3><ul class="footer-links"><li><a href="../services/new-fastag.html">New FASTag</a></li><li><a href="../services/fastag-recharge.html">Recharge</a></li><li><a href="../services/fastag-kyc-update.html">KYC update</a></li><li><a href="../services/fastag-replacement.html">Replacement</a></li><li><a href="../services/fastag-annual-pass.html">Annual pass</a></li><li><a href="../services/fastag-status-check.html">Status check</a></li><li><a href="../services/e-challan.html">E-challan</a></li></ul></div>
            <div><h3>Company</h3><ul class="footer-links"><li><a href="index.html">All cities</a></li><li><a href="../banks/index.html">FASTag by bank</a></li><li><a href="../pricing.html">Charges</a></li><li><a href="../tools/fastag-annual-pass-calculator.html">Pass calculator</a></li><li><a href="../index.html#faq">FAQ</a></li><li><a href="../blog/index.html">Guides &amp; blog</a></li><li><a href="/help/">FASTag Hindi me</a></li><li><a href="/about">About us</a></li><li><a href="/contact">Contact</a></li></ul></div>
            <div class="footer-contact"><h3>Reach us</h3><div class="row"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-phone"/></svg><span>{phone_d}</span></div><div class="row"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-pin"/></svg><span>Shivraj Nagar, Rahatani, Pimpri-Chinchwad, Maharashtra 411017</span></div></div>
        </div>
        <div class="footer-geo"><span>Popular areas:</span><a href="/pune">Pune</a><a href="/cities/fastag-mumbai">Mumbai</a><a href="/cities/fastag-noida">Noida</a><a href="/cities/fastag-ambedkar-nagar">Ambedkar Nagar</a><a href="/cities/fastag-ahmedabad">Ahmedabad</a><a href="/cities/fastag-vadodara">Vadodara (Baroda)</a><a href="/cities/fastag-mehsana">Mehsana</a><a href="/cities/fastag-patan">Patan</a><a href="/states/fastag-maharashtra">Maharashtra</a><a href="/states/fastag-uttar-pradesh">Uttar Pradesh</a><a href="/states/fastag-gujarat">Gujarat</a><a href="/states/">All states</a></div>
        <div class="footer-geo"><span>By bank:</span><a href="/banks/sbi-fastag">SBI</a><a href="/banks/hdfc-fastag">HDFC</a><a href="/banks/icici-fastag">ICICI</a><a href="/banks/axis-bank-fastag">Axis</a><a href="/banks/kotak-fastag">Kotak</a><a href="/banks/idfc-first-fastag">IDFC FIRST</a><a href="/banks/bank-of-baroda-fastag">Bank of Baroda</a><a href="/banks/airtel-payments-bank-fastag">Airtel</a><a href="/banks/paytm-fastag-migration">Paytm</a><a href="/banks/">All banks</a></div>
        <div class="footer-bottom"><div>© <span id="year">2026</span> FASTagService.in — All rights reserved.</div><div><a href="/about">About</a> · <a href="/contact">Contact</a> · <a href="/privacy-policy">Privacy policy</a> · <a href="/refund-policy">Refunds</a> · <a href="/terms">Terms</a> · <a href="/hi/" lang="hi">हिंदी</a></div></div>
    </div>
    <div class="disclaimer"><div class="container">FASTagService.in is an independent FASTag service facilitator. We are not affiliated with, endorsed by, or an official channel of NHAI, IHMCL, NPCI, any issuing bank, or any traffic or transport authority. "FASTag" and bank names are trademarks of their respective owners.</div></div>
</footer>

<div class="mbar" aria-label="Quick contact">
  <a class="btn btn-ghost" href="tel:+919452181700"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-phone"/></svg> Call</a>
  <a class="btn btn-wa" href="https://wa.me/{wa}?text=Hi%2C%20I%20need%20help%20with%20FASTag" target="_blank" rel="noopener"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-whatsapp"/></svg> WhatsApp</a>
</div>
<script src="/assets/js/main.js"></script>
</body>
</html>
"""

# ---------------------------------------------------------------------------
# Priority service areas get extra depth: a toll-plaza table, extra prose
# sections and extra FAQs on top of the six auto-generated ones. Merged into
# the city dicts below so the dataset above stays readable.
# ---------------------------------------------------------------------------

DOCS_UL = """            <ul class="ticks">
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>RC</strong> — photo of the registration certificate, front and back</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>Vehicle photo</strong> — one clear shot showing the number plate</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>Owner ID</strong> — Aadhaar, PAN, driving licence or passport</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>Commercial vehicles</strong> — permit and fitness certificate as well</li>
            </ul>
            <p>That is the whole list. Send them on WhatsApp and we handle the rest — see the <a href="../services/new-fastag.html">new FASTag</a> and <a href="../services/fastag-kyc-update.html">KYC update</a> pages for the detail on each.</p>"""

DEEP = {

"noida": dict(
  nearby=["greater-noida", "delhi", "ghaziabad"],
  plazas=[
    ("Jewar", "Yamuna Expressway", "First plaza on the Agra and Mathura run; the busiest point for Noida traffic heading south"),
    ("Chhijarsi", "NH 9, towards Hapur", "The Ghaziabad&ndash;Hapur leg, with a heavy commuter and freight mix"),
    ("Eastern Peripheral Expressway", "EPE bypass ring", "Closed, distance-based tolling &mdash; your tag is read at entry and charged at exit, so a low balance strands you there"),
    ("Delhi&ndash;Meerut Expressway", "Dasna&ndash;Meerut section", "Charged by distance on the Meerut leg; the Delhi&ndash;Dasna stretch is free"),
    ("DND Flyway", "Noida&ndash;Delhi direct link", "No toll since 2016 &mdash; nothing is deducted here, so do not let anyone tell you otherwise"),
  ],
  extra=[
   ("Noida commuters and the balance that keeps running out",
    """            <p>Noida is unusual: you can drive a week inside the city and never pass a plaza, then lose a few hundred rupees in a single afternoon the moment you turn onto the Yamuna Expressway or head out on NH 9. That pattern is exactly what catches people out &mdash; the tag sits untouched, the balance drifts down below the plaza minimum, and the first deduction of the month is the one that fails.</p>
            <p>If your running is mostly Noida&ndash;Greater Noida with an occasional Agra or Hapur trip, keep a standing balance rather than topping up per journey. We can <a href="../services/fastag-recharge.html">recharge any NETC issuer</a> in minutes on WhatsApp, so there is no reason to travel for it.</p>"""),
   ("Documents we need for a Noida FASTag", DOCS_UL),
  ],
  faqs=[
   ("Is there a toll on the DND Flyway or the Noida-Greater Noida Expressway?",
    "No. The DND Flyway has carried no toll since 2016, and the Noida-Greater Noida Expressway has no plaza on it either. "
    "Your FASTag matters the moment those roads feed into the tolled network - the Yamuna Expressway at Pari Chowk, "
    "NH 9 towards Hapur, or the Eastern Peripheral Expressway."),
   ("How much FASTag balance do I need for a Noida to Agra round trip?",
    "Keep enough for both legs of the Yamuna Expressway plus a margin - the expressway is distance-tolled and the return "
    "charge lands separately. Send us your vehicle number before you set off and we will top the tag up to a comfortable "
    "level so the homeward plaza is not the one that fails."),
   ("Do you deliver a new FASTag in Noida, or do I have to collect it?",
    "Either. Tell us the sector and we will confirm delivery, or you can collect. Everything after issuance - recharge, "
    "KYC, status checks, challan lookups - is handled remotely over WhatsApp, so a Noida vehicle never needs a second visit."),
  ],
),

"delhi": dict(
  nearby=["noida", "greater-noida", "gurugram"],
  plazas=[
    ("Kherki Daula", "NH 48, Delhi&ndash;Jaipur via Gurugram", "The single busiest plaza for Delhi drivers heading south-west"),
    ("Delhi&ndash;Meerut Expressway", "Dasna&ndash;Meerut section", "Distance-based; the Delhi&ndash;Dasna stretch carries no toll"),
    ("Eastern &amp; Western Peripheral Expressways", "EPE and KMP bypass rings", "Closed, distance-based tolling read off your FASTag at the exit"),
    ("Delhi&ndash;Mumbai Expressway", "Sohna onward", "Now the main south-bound freight route out of the capital, fully tolled"),
    ("MCD border RFID points", "Commercial entry into Delhi", "A separate MCD tag, not FASTag &mdash; goods vehicles need both to enter without being stopped"),
  ],
  extra=[
   ("The Delhi detail most FASTag pages miss: commercial vehicles need two tags",
    """            <p>For a private car, Delhi is simple &mdash; one FASTag covers the plazas on NH 48, the peripheral expressways and the Meerut and Mumbai corridors. For goods vehicles it is not. Commercial vehicles entering Delhi are charged toll and the Environment Compensation Charge at the city&rsquo;s border points through a <strong>separate MCD RFID tag</strong>, which is a different system from NETC FASTag and is topped up separately.</p>
            <p>Operators find this out the hard way, usually at a border point with a loaded vehicle. If you run goods vehicles into Delhi, you need both tags funded. We issue and <a href="../services/fastag-recharge.html">recharge the NETC FASTag</a> side and will tell you plainly where the MCD tag has to be arranged, rather than pretending one tag does both.</p>"""),
   ("NCR running: one tag, five jurisdictions",
    """            <p>A Delhi vehicle crosses into Haryana and Uttar Pradesh constantly, and the toll logic changes as it goes &mdash; open plazas on NH 48, closed distance-tolling on EPE and KMP, free stretches like the DND Flyway and the Delhi&ndash;Dasna leg. The FASTag itself does not care about the border; it is the balance and the KYC that decide whether you get through.</p>
            <p>If you commute across NCR, check the <a href="/cities/fastag-noida">Noida</a>, <a href="/cities/fastag-greater-noida">Greater Noida</a>, <a href="../cities/fastag-ghaziabad.html">Ghaziabad</a>, <a href="../cities/fastag-gurugram.html">Gurugram</a> and <a href="../cities/fastag-faridabad.html">Faridabad</a> pages for the plazas on each leg. One working tag covers all of them.</p>"""),
  ],
  faqs=[
   ("Do commercial vehicles entering Delhi need something besides FASTag?",
    "Yes. Goods vehicles entering Delhi are charged toll and the Environment Compensation Charge through a separate MCD "
    "RFID tag at the border points. That is a different system from NETC FASTag and is funded separately - you need both "
    "topped up. We handle the FASTag side and will tell you honestly that the MCD tag is arranged elsewhere."),
   ("Which roads out of Delhi are toll-free?",
    "The DND Flyway carries no toll, and on the Delhi-Meerut Expressway the Delhi-Dasna stretch is free with charging "
    "starting on the Meerut leg. Almost everything else - NH 48 towards Gurugram and Jaipur, EPE, KMP and the "
    "Delhi-Mumbai Expressway - is tolled and runs on FASTag."),
   ("Can you sort a Delhi-registered FASTag if I live in Noida or Gurugram?",
    "Yes. The tag is tied to the vehicle, not to where you happen to park it. Send the vehicle number and we handle "
    "issuance, recharge, KYC and challan lookups for any DL-series vehicle anywhere in NCR, entirely over WhatsApp."),
  ],
),

"lucknow": dict(
  nearby=["ayodhya", "kanpur", "ambedkar-nagar"],
  plazas=[
    ("Agra&ndash;Lucknow Expressway", "Lucknow&ndash;Agra, 302 km", "Closed, distance-based tolling &mdash; one long charge, so the balance has to cover the whole run"),
    ("Purvanchal Expressway", "Lucknow&ndash;Ghazipur, 341 km", "Entry near Chand Sarai; charged by distance at the exit, including the Ayodhya and Ambedkar Nagar interchanges"),
    ("NH 27", "Lucknow&ndash;Ayodhya&ndash;Gorakhpur", "The pilgrim and freight corridor east; conventional plazas along the way"),
    ("NH 27 / NH 19", "Lucknow&ndash;Kanpur", "Daily commuter and industrial traffic between the two cities"),
  ],
  extra=[
   ("Lucknow runs on long expressway hops, not short plaza hops",
    """            <p>Most of UP&rsquo;s tolled kilometres are closed, distance-based expressways rather than open plazas &mdash; Agra&ndash;Lucknow and Purvanchal both read your tag at entry and charge at the exit. That changes what &ldquo;enough balance&rdquo; means. A tag with a couple of hundred rupees will take you through an open plaza and then fail at the end of a 300 km expressway run, in the one place where there is no easy alternative.</p>
            <p>Before a long run on either expressway, send us the vehicle number and we will <a href="../services/fastag-status-check.html">check the balance and status</a> and top it up. It takes a minute and it is the cheapest insurance on the trip.</p>"""),
   ("Lucknow to Ayodhya, Ambedkar Nagar and the east",
    """            <p>Lucknow is the staging point for the whole eastern corridor. Taxi operators running pilgrims to <a href="/cities/fastag-ayodhya">Ayodhya</a>, goods vehicles heading for <a href="/cities/fastag-ambedkar-nagar">Ambedkar Nagar</a> and Tanda, and the long hauls to <a href="../cities/fastag-varanasi.html">Varanasi</a> and <a href="../cities/fastag-gorakhpur.html">Gorakhpur</a> all start here, and all of them are tolled end to end.</p>
            <p>For operators running the same route daily, the right answer is usually a correctly classed tag plus a standing balance &mdash; and for private cars, possibly the <a href="../services/fastag-annual-pass.html">NHAI annual pass</a>. Our <a href="../tools/fastag-annual-pass-calculator.html">pass calculator</a> will tell you in a few seconds whether it pays for your running.</p>"""),
  ],
  faqs=[
   ("How does tolling work on the Agra-Lucknow and Purvanchal Expressways?",
    "Both are closed, distance-based systems. Your FASTag is read when you enter and the charge for the distance you "
    "actually travelled is deducted when you exit. There are no small plaza-by-plaza deductions along the way, so the "
    "balance needs to cover the whole journey before you join the expressway."),
   ("Can you issue a FASTag for a UP 32 taxi running Lucknow to Ayodhya daily?",
    "Yes. Send the RC and permit and we will confirm the correct commercial class before issuing, so the plaza never "
    "charges you the wrong rate. For a vehicle on that route every day we would also set up a standing balance and "
    "monthly statements so the toll spend is reconcilable."),
  ],
),

"pimpri-chinchwad": dict(
  plazas=[
    ("Urse", "Mumbai&ndash;Pune Expressway", "The Pune-side plaza on the Expressway; the one PCMC commuters hit first"),
    ("Khalapur", "Mumbai&ndash;Pune Expressway", "The Mumbai-side plaza on the same run; both legs charge separately"),
    ("Khed Shivapur", "NH 48, Pune&ndash;Satara&ndash;Bengaluru", "The southbound plaza for anything heading down NH 48"),
    ("Dehu Road / Katraj bypass", "NH 48 and the PCMC bypass", "The industrial belt&rsquo;s own through-traffic route"),
  ],
  extra=[
   ("Our counter is here, in Rahatani",
    """            <p>Pimpri-Chinchwad is not just another entry in a city list for us &mdash; our counter is at Shivraj Nagar, Rahatani, a few minutes from the Expressway entry at Ravet. If you would rather hand over an RC in person than send a photo, this is the one place you can.</p>
            <p>Everything else &mdash; <a href="../services/fastag-recharge.html">recharge</a>, <a href="../services/fastag-kyc-update.html">KYC</a>, <a href="../services/fastag-status-check.html">status checks</a>, <a href="../services/e-challan.html">challan lookups</a> &mdash; we still do over WhatsApp, because there is no reason to make you drive for it.</p>"""),
   ("Fleet tags for the Bhosari and Chakan belt",
    """            <p>PCMC runs on commercial vehicles: Bhosari MIDC, the Chakan auto plants, and the container movement down NH 48. For an operator, the two things that actually cost money are the wrong vehicle class on the tag &mdash; which means being charged the wrong rate at every single plaza &mdash; and a tag going hotlisted mid-route.</p>
            <p>We issue in bulk with the class checked against each RC, recharge centrally so no vehicle is stranded, and provide statements you can reconcile against trips. See <a href="/states/fastag-maharashtra">FASTag across Maharashtra</a> for the wider corridor picture, or the <a href="../pricing.html">charges page</a> for what each service costs.</p>"""),
  ],
  faqs=[
   ("Can I visit your counter in Pimpri-Chinchwad instead of doing it on WhatsApp?",
    "Yes. Our counter is at Shivraj Nagar, Rahatani, Pimpri-Chinchwad 411017, open 8am to 9pm. Bring the RC and the "
    "vehicle. That said, recharge, KYC, status checks and challan lookups are all handled remotely, so most customers "
    "never need to come in."),
   ("Do you issue FASTags in bulk for PCMC fleets?",
    "Yes - that is a large part of what we do here, given Bhosari MIDC and the Chakan belt. Send the RC list and we "
    "confirm the correct class for each vehicle before issuing, then set up central recharge and statements you can "
    "reconcile against trips."),
  ],
),

}

NEW_CITIES = [
 dict(slug="greater-noida", name="Greater Noida", state="Uttar Pradesh", sc="IN-UP", rto="UP 16",
   corridors=["Yamuna Expressway", "Eastern Peripheral Expressway", "Noida–Greater Noida Expressway", "NH 34 (Dadri–Bulandshahr)"],
   areas=["Pari Chowk", "Alpha 1", "Alpha 2", "Beta 1", "Gamma 1", "Delta 1", "Knowledge Park", "Jaypee Greens", "Sector Omega", "Techzone 4", "Greater Noida West", "Gaur City", "Bisrakh", "Surajpur", "Kasna", "Dadri"],
   intro="Greater Noida sits at the head of the Yamuna Expressway, with the Jewar airport corridor and the Eastern Peripheral ring on its doorstep.",
   context="Greater Noida is where Delhi NCR meets the long-distance expressway network. Pari Chowk feeds straight onto the Yamuna Expressway towards Jewar, Mathura and Agra; the Eastern Peripheral ring carries the freight that bypasses Delhi; and the Kasna and Surajpur industrial sectors put thousands of goods vehicles on tolled road every day. A tag with a thin balance is fine inside the sectors and useless the moment you join the expressway.",
   nearby=["noida", "delhi", "ghaziabad"],
   plazas=[
     ("Jewar", "Yamuna Expressway", "The first charge out of Pari Chowk and the gateway to the Noida airport corridor"),
     ("Mathura", "Yamuna Expressway", "Mid-point on the Agra run; the expressway is distance-tolled, so this is part of one longer charge"),
     ("Eastern Peripheral Expressway", "EPE bypass ring", "Closed, distance-based tolling read off your tag at the exit"),
     ("Chhijarsi", "NH 9, towards Hapur", "The eastbound commuter and freight leg via Noida and Ghaziabad"),
   ],
   extra=[
    ("Jewar airport and what it does to a Greater Noida toll bill",
     """            <p>The Noida International Airport at Jewar has turned a once-quiet stretch of the Yamuna Expressway into a daily commute. Cab and taxi operators running Pari Chowk to Jewar and back are now paying expressway toll twice a day, every day, and that is a very different spend pattern from the occasional Agra trip the tag was topped up for.</p>
             <p>If you are running that route commercially, the vehicle class on the tag matters more than anything else &mdash; get it wrong and every single trip is billed at the wrong rate. Send us the RC and permit and we will check it before issuing. For private cars doing the airport run often, the <a href="../tools/fastag-annual-pass-calculator.html">annual pass calculator</a> will show whether the &#8377;3,000 <a href="../services/fastag-annual-pass.html">NHAI pass</a> pays for itself.</p>"""),
    ("Fleet and institutional tags in Kasna, Surajpur and the Ecotech sectors",
     """            <p>Greater Noida&rsquo;s industrial sectors move goods on tolled road constantly &mdash; down the Yamuna Expressway, around the Eastern Peripheral ring, and out on NH 34 towards Bulandshahr. For an operator, the two expensive failures are a wrongly classed tag and a vehicle hotlisted mid-route with a load on board.</p>
             <p>We issue in bulk with the class verified against each RC, recharge centrally so nothing is stranded at an exit gantry, and hand over statements that reconcile against trips. See <a href="/states/fastag-uttar-pradesh">FASTag across Uttar Pradesh</a> for the full corridor picture.</p>"""),
    ("Documents we need for a Greater Noida FASTag", DOCS_UL),
   ],
   faqs=[
    ("Is there a toll on the Noida to Greater Noida Expressway?",
     "No, that stretch has no plaza. Your FASTag starts mattering at Pari Chowk, where the road feeds onto the "
     "Yamuna Expressway, and on the Eastern Peripheral Expressway and NH 9 - all of which are tolled and run on NETC FASTag."),
    ("How is the Yamuna Expressway toll charged from Greater Noida?",
     "By distance. Your tag is read when you join the expressway and the charge for the distance travelled is deducted "
     "at the exit, so the balance has to cover the whole run before you set off - not just the first plaza."),
    ("Can you issue a commercial FASTag for a Greater Noida to Jewar airport taxi?",
     "Yes. Send the RC and the permit and we will confirm the correct commercial class before issuing, so the expressway "
     "never bills you at the wrong rate. For a vehicle doing that run twice a day we would also set up a standing "
     "balance and monthly statements."),
   ]),

 dict(slug="ayodhya", name="Ayodhya", state="Uttar Pradesh", sc="IN-UP", rto="UP 42",
   corridors=["NH 27 (Lucknow–Ayodhya–Gorakhpur)", "Purvanchal Expressway", "NH 330 (Ayodhya–Sultanpur)", "Ayodhya Bypass"],
   areas=["Ram Path", "Ayodhya Dham", "Naya Ghat", "Saket", "Civil Lines", "Faizabad", "Ranopali", "Darshan Nagar", "Sahadatganj", "Rikabganj", "Devkali", "Chowk"],
   intro="Ayodhya has become one of India's busiest pilgrim destinations, and almost every vehicle arriving here has come down a tolled highway to get in.",
   context="Ayodhya&rsquo;s traffic is unlike any other city its size. Cars, tempo travellers and full coaches arrive continuously from Lucknow on NH 27, from the Purvanchal Expressway interchanges, and from Gorakhpur and Varanasi in the east &mdash; all tolled routes. For the taxi and coach operators who do this run daily, the FASTag is a working expense, and the vehicle class on it decides whether every single trip is billed correctly.",
   nearby=["lucknow", "ambedkar-nagar", "gorakhpur"],
   extra=[
    ("Pilgrim vehicles: getting the class right matters more here than anywhere",
     """            <p>Ayodhya runs on passenger vehicles that are not ordinary cars &mdash; tempo travellers, mini buses and full coaches. FASTag charges by vehicle class, and the class is decided by the vehicle category and axle count, not by how full it is. A tempo traveller tagged as a car, or a coach tagged a class too low, means the plaza either bills you wrong or refuses the tag and hotlists it.</p>
             <p>Operators who get this wrong usually discover it after weeks of running. Send us the RC and permit for each vehicle and we will confirm the class against it before issuing &mdash; see the <a href="../services/new-fastag.html">new FASTag</a> page for how classes work, or the <a href="../blog/fastag-vehicle-classes-explained.html">vehicle class guide</a> for the detail.</p>"""),
    ("Is the &#8377;3,000 annual pass worth it for Ayodhya running?",
     """            <p>Often not &mdash; and it is worth knowing why before you pay for it. The NHAI FASTag Annual Pass is only for <strong>private, non-commercial</strong> cars, jeeps and vans, and it covers 200 trips or one year on National Highway plazas, whichever comes first. A commercial taxi or a coach running pilgrims does not qualify for it at all, whatever anybody tells you.</p>
             <p>For a private car that drives to Ayodhya a few times a year, it rarely pays. For a private car commuting a tolled highway most weeks, it often does. Our <a href="../tools/fastag-annual-pass-calculator.html">pass calculator</a> works it out from your actual trip count in a few seconds, and the <a href="../services/fastag-annual-pass.html">annual pass page</a> explains the conditions in full.</p>"""),
    ("Documents we need for an Ayodhya FASTag", DOCS_UL),
   ],
   faqs=[
    ("Which tolled routes do vehicles take to reach Ayodhya?",
     "The main approaches are NH 27 from Lucknow in the west and Gorakhpur in the east, the Purvanchal Expressway "
     "interchanges to the south, and NH 330 from Sultanpur. All of them are tolled and run on NETC FASTag, so a "
     "working tag with a real balance is part of the trip whichever way you come in."),
    ("What FASTag class does a tempo traveller or coach need for Ayodhya trips?",
     "It depends on the vehicle category and axle count, not on seating alone - a tempo traveller is not a car and a "
     "coach is not a light vehicle. Send us the RC and permit and we will confirm the correct class before issuing, "
     "because the wrong class means every trip is billed at the wrong rate or the tag gets hotlisted."),
    ("Does the NHAI annual pass work for a commercial Ayodhya taxi?",
     "No. The 3,000 rupee annual pass is only for private, non-commercial cars, jeeps and vans, and covers 200 trips "
     "or one year on National Highway plazas. Commercial taxis and coaches are not eligible, regardless of what they "
     "are told by anyone selling it."),
   ]),

 dict(slug="ambedkar-nagar", name="Ambedkar Nagar", state="Uttar Pradesh", sc="IN-UP", rto="UP 45",
   corridors=["Purvanchal Expressway", "NH 233 (Akbarpur–Azamgarh)", "Akbarpur–Ayodhya Road", "Tanda–Basti Road"],
   areas=["Akbarpur", "Tanda", "Jalalpur", "Baskhari", "Katehari", "Alapur", "Bhiti", "Rajesultanpur", "Ashrafpur Kichhauchha", "Malipur", "Shahzadpur", "Bhiyaon"],
   intro="The Purvanchal Expressway runs straight through Ambedkar Nagar district, putting Akbarpur and Tanda on a fully tolled route to Lucknow and Ghazipur.",
   context="Ambedkar Nagar used to be off the expressway map. The Purvanchal Expressway changed that: Akbarpur now sits on a 341 km distance-tolled corridor that reaches Lucknow in one direction and Ghazipur in the other. Tanda&rsquo;s cloth trade moves goods on it, pilgrim coaches to Ashrafpur Kichhauchha and on to Ayodhya use it, and commuters to Lucknow who once lost a day to the journey now do it in hours &mdash; all of them on FASTag.",
   nearby=["ayodhya", "lucknow", "varanasi"],
   extra=[
    ("The Purvanchal Expressway through Ambedkar Nagar",
     """            <p>The Purvanchal Expressway is closed, distance-based tolling &mdash; not a string of small plazas. Your FASTag is read when you join at an interchange and the charge for the distance you actually travelled is deducted when you leave. For a run from Akbarpur to Lucknow or east towards Azamgarh and Ghazipur, that means the balance has to cover the whole journey <em>before</em> you get on.</p>
             <p>This is the single most common way drivers here get caught out: a tag with a couple of hundred rupees on it is fine on an ordinary highway and fails at an expressway exit gantry, which is the worst possible place for it. Send us the vehicle number before a long run and we will <a href="../services/fastag-status-check.html">check the balance and status</a> and top it up in minutes.</p>"""),
    ("Tanda, Jalalpur and commercial tags for the cloth trade",
     """            <p>Tanda&rsquo;s powerloom and cloth trade moves goods out towards Lucknow, Varanasi and beyond, and Jalalpur and Akbarpur add their own goods traffic on NH 233. For a goods vehicle, the vehicle class on the tag is the number that matters: it is set by axle count, and a wrong class means being overcharged at every plaza and every expressway exit for as long as the tag is in use.</p>
             <p>We check the class against each RC before issuing, recharge centrally for operators running several vehicles, and provide statements that reconcile against trips. See <a href="/states/fastag-uttar-pradesh">FASTag across Uttar Pradesh</a> for the wider corridor view, or the <a href="../blog/fastag-for-commercial-vehicles-and-fleets.html">fleet guide</a> for how bulk issuance works.</p>"""),
    ("Documents we need for an Ambedkar Nagar FASTag", DOCS_UL),
   ],
   faqs=[
    ("Does the Purvanchal Expressway pass through Ambedkar Nagar?",
     "Yes. The expressway runs through Ambedkar Nagar district, with interchange access near Akbarpur, linking it to "
     "Lucknow in one direction and Azamgarh, Mau and Ghazipur in the other. It is tolled by distance and runs entirely "
     "on NETC FASTag."),
    ("How much balance do I need for Akbarpur to Lucknow on the expressway?",
     "Enough to cover the full distance in one charge, because closed tolling deducts at the exit rather than in small "
     "steps along the way. Send us your vehicle number before you leave and we will check the balance and top it up - "
     "running out at an exit gantry is a far worse problem than running out at a plaza."),
    ("Can you issue a FASTag for a UP 45 goods vehicle from Tanda or Jalalpur?",
     "Yes. Send the RC, permit and fitness certificate and we confirm the correct axle class before issuing, so the tag "
     "is never billed at the wrong rate. For operators running several vehicles we set up central recharge and monthly "
     "statements as well."),
   ]),
 dict(slug="mehsana", name="Mehsana", state="Gujarat", sc="IN-GJ", rto="GJ 02",
   corridors=["NH 48 (Ahmedabad–Palanpur)", "NH 68 (Mehsana–Patan–Radhanpur)", "Mehsana–Visnagar–Vadnagar road", "Becharaji–Modhera road"],
   areas=["Modhera Road", "Radhanpur Road", "Nagalpur", "Palavasna", "Dediyasan GIDC", "Highway side (NH 48)", "Visnagar", "Kadi", "Kalol", "Unjha", "Vijapur", "Vadnagar", "Kheralu", "Becharaji"],
   intro="Mehsana sits on NH 48 between Ahmedabad and Palanpur, the tolled run north to Rajasthan and Delhi.",
   context="The Ahmedabad–Mehsana stretch is one of Gujarat's busiest commuter and freight corridors. ONGC field traffic, dairy tankers and the auto belt around Becharaji and Hansalpur keep goods vehicles on NH 48 all day, and thousands of people commute to Ahmedabad daily. A hotlisted tag shows up on the very next trip, so a balance and KYC check before the week starts saves a cash queue at the plaza.",
   nearby=["patan", "ahmedabad", "gandhinagar"]),
 dict(slug="patan", name="Patan", state="Gujarat", sc="IN-GJ", rto="GJ 24",
   corridors=["NH 68 (Mehsana–Patan–Radhanpur)", "NH 27 at Radhanpur (Kutch–Rajasthan run)", "Patan–Sidhpur road", "Patan–Chanasma–Becharaji road"],
   areas=["Station Road", "Rani ki Vav area", "Hingalachachar", "Anand Sarovar", "GIDC Patan", "Sidhpur", "Chanasma", "Harij", "Sami", "Radhanpur", "Santalpur", "Shankheshwar"],
   intro="Patan reaches Mehsana and Ahmedabad on NH 68, and joins the Kutch–Rajasthan run on NH 27 at Radhanpur.",
   context="Inside Patan you rarely meet a plaza; the tolls come on the Mehsana–Ahmedabad run and once you join NH 27 at Radhanpur for Kutch or Rajasthan. Pilgrim traffic to Shankheshwar and Sidhpur and the salt and farm freight out of Santalpur keep those corridors busy. A tag that has sat idle for months is often hotlisted for pending KYC, which is where most Patan calls to us begin.",
   nearby=["mehsana", "ahmedabad", "gandhinagar"]),
]

CITIES.extend(NEW_CITIES)
for _c in CITIES:
    _c.update(DEEP.get(_c["slug"], {}))

# LocalBusiness asserts a physical place of business. We have exactly one, in
# Rahatani, so only the pages that are genuinely about that location may claim
# it; every other city and state page describes a service delivered remotely and
# gets a plain Organization provider instead. LocalBusiness is a subtype of
# Organization, so the shared @id stays consistent across both forms.
ORG_PROVIDER = ('{"@type":"Organization","@id":"https://fasttagservice.in/#organization",'
                '"name":"FASTag Service","url":"https://fasttagservice.in/",'
                '"telephone":"+91-94521-81700"}')
LOCAL_PROVIDER = ('{"@type":"LocalBusiness","@id":"https://fasttagservice.in/#organization",'
                  '"name":"FASTag Service","url":"https://fasttagservice.in/",'
                  '"telephone":"+91-94521-81700",'
                  '"address":{"@type":"PostalAddress","streetAddress":"Shivraj Nagar, Rahatani",'
                  '"addressLocality":"Pimpri-Chinchwad","addressRegion":"Maharashtra",'
                  '"postalCode":"411017","addressCountry":"IN"},'
                  '"openingHours":"Mo-Su 08:00-21:00"}')
LOCAL_BUSINESS_PAGES = {"pimpri-chinchwad"}

STATE_SLUG = {
 "Maharashtra":"maharashtra","Uttar Pradesh":"uttar-pradesh","Gujarat":"gujarat",
 "Rajasthan":"rajasthan","Haryana":"haryana","Tamil Nadu":"tamil-nadu",
 "Madhya Pradesh":"madhya-pradesh","Delhi":"delhi","Karnataka":"karnataka",
 "Telangana":"telangana","West Bengal":"west-bengal","Bihar":"bihar",
 "Chandigarh":"chandigarh","Punjab":"punjab","Kerala":"kerala",
 "Andhra Pradesh":"andhra-pradesh","Odisha":"odisha",
 "Uttarakhand":"uttarakhand","Jharkhand":"jharkhand",
 "Chhattisgarh":"chhattisgarh","Assam":"assam",
}

MULTI_STATES = {st for st, k in collections.Counter(c["state"] for c in CITIES).items() if k >= 2}


def build_faq(c, qa_base):
    """-> (visible HTML section, JSON-LD script block)"""
    qa = list(qa_base) + [tuple(x) for x in c.get("faqs", [])]
    items = "\n".join(
        '                <div class="faq-item">\n'
        '                    <button class="faq-q" type="button">' + html.escape(q) +
        '<svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-chevron-down"/></svg></button>\n'
        '                    <div class="faq-a"><p>' + html.escape(a) + '</p></div>\n'
        '                </div>'
        for q, a in qa)
    sec = ('\n<section class="section" id="faq">\n'
           '    <div class="container">\n'
           '        <div class="section-head center"><span class="eyebrow">FAQ</span>'
           '<h2 class="section-title">FASTag in ' + c["name"] + ' &mdash; common questions</h2></div>\n'
           '        <div class="faq-list" style="max-width:820px;margin:0 auto">\n'
           + items + '\n        </div>\n    </div>\n</section>\n')
    ld = {"@context": "https://schema.org", "@type": "FAQPage",
          "mainEntity": [{"@type": "Question", "name": q,
                          "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}
    ldb = ('    <script type="application/ld+json">\n    '
           + json.dumps(ld, ensure_ascii=False) + '\n    </script>\n')
    return sec, ldb


def build_plazas(c):
    rows = c.get("plazas")
    if not rows:
        return ""
    trs = "\n".join(
        '                    <tr><td><strong>' + _esc(nm) + '</strong></td><td>'
        + _esc(rt) + '</td><td>' + _esc(nt) + '</td></tr>'
        for nm, rt, nt in rows)
    n = c["name"]
    return ('\n            <h2>Toll plazas ' + n + ' drivers pass through</h2>\n'
            '            <p>These are the plazas you actually meet on the way in and out of ' + n +
            '. Every one of them is a FASTag lane — keep a balance that covers the round trip, '
            'not just the outbound leg.</p>\n'
            '            <div class="ptable-wrap">\n            <table class="ptable">\n'
            '                <thead><tr><th>Toll plaza</th><th>On route</th><th>Why it matters</th></tr></thead>\n'
            '                <tbody>\n' + trs + '\n                </tbody>\n'
            '            </table>\n            </div>\n'
            '            <p class="fineprint">Plaza names and locations as commonly signposted. NHAI and '
            'the state road authorities revise toll rates, and occasionally plaza locations, so treat the '
            'board at the plaza as the final word on the fare.</p>\n')


def build_extra(c):
    out = []
    for head, body in c.get("extra", []):
        out.append('\n            <h2>' + html.escape(head) + '</h2>\n' + body + '\n')
    return "".join(out)


# ---------------------------------------------------------------------------
# Content variation for the long-tail city pages.
#
# Every city page used to run the same six FAQs and the same prose blocks with
# the city name swapped in, which put generic pages at ~71% textual similarity
# to each other (worst pair 84%) and made the FAQ alone 48% of the page. Google
# treats that pattern as doorway pages.
#
# Each city now draws a different subset of questions and a different phrasing
# of each prose block, chosen deterministically from the slug so builds stay
# reproducible and a page's content does not churn between runs. The facts
# injected are the city's own: its RTO series, its real toll corridors, its
# areas and its neighbours. Nothing here invents anything about a city that is
# not already in the dataset.
# ---------------------------------------------------------------------------
import hashlib as _hl
import random as _rnd


def _rng(slug, seed=0):
    return _rnd.Random(int(_hl.sha1(("%s#%d" % (slug, seed)).encode()).hexdigest()[:12], 16))


def _facts(c):
    corr, ar = c["corridors"], c["areas"]
    nb = [BY_SLUG[s]["name"] for s in c.get("nearby", []) if s in BY_SLUG]
    return dict(
        n=c["name"], rto=c["rto"], state=c["state"],
        corr1=corr[0], corr2=corr[1] if len(corr) > 1 else corr[0],
        ncorr=len(corr),
        corr_txt=(", ".join(corr[:-1]) + " and " + corr[-1]) if len(corr) > 1 else corr[0],
        a1=ar[0], a2=ar[1] if len(ar) > 1 else ar[0], a3=ar[2] if len(ar) > 2 else ar[0],
        areas3=", ".join(ar[:3]), areas6=", ".join(ar[:6]),
        nb_txt=(", ".join(nb[:-1]) + " and " + nb[-1]) if len(nb) > 1 else (nb[0] if nb else c["state"]),
        phone=PHONE_D,
    )


# --- the anchor question: always present, four phrasings ------------------
ANCHOR = ("How do I get a new FASTag in {n}?", [
 "Send a WhatsApp to {phone} with a photo of your RC and the vehicle number. We confirm the correct "
 "vehicle class, issue the tag from whichever NETC bank suits you, and tell you where to collect it or "
 "have it delivered in {n}. Vehicles on the {rto} series are usually handled the same day.",

 "It starts with a photo. Send your RC and vehicle number on WhatsApp to {phone} and we check the vehicle "
 "class against the registration before anything is issued, because the wrong class means the wrong toll "
 "rate at every plaza. Once that is confirmed we issue the tag and arrange collection or delivery in {n}.",

 "Message us on {phone} with the RC and the vehicle number. There is no form to fill in and no queue. We "
 "confirm the class, issue from a NETC bank that fits how you prefer to recharge, and get the tag to you in "
 "{n} — usually the same day for a {rto} vehicle.",

 "Two things get it moving: a photo of the RC and the vehicle number, sent to {phone} on WhatsApp. We verify "
 "the vehicle class first, then issue the tag from whichever NETC issuer makes sense for you and sort "
 "collection or delivery within {n}.",
])

# --- pool: each city draws six of these -----------------------------------
FAQ_POOL = [
 ("Can I recharge my FASTag in {n} without visiting a counter?",
  "Yes. Recharge is fully remote — send your vehicle number and the amount on WhatsApp and we top up the tag "
  "on any NETC issuer within minutes. You do not need to travel anywhere in {n} to do it."),

 ("Which toll plazas near {n} need a FASTag?",
  "All of them. The routes {n} drivers use most — {corr_txt} — run entirely on NETC FASTag and the lanes are "
  "cashless. Without a working tag you pay the higher cash rate at the plaza, where that option still exists at all."),

 ("My FASTag is blacklisted — can you fix it from {n}?",
  "Usually yes. A tag goes blacklisted for one of three reasons: low balance, incomplete or expired KYC, or the "
  "issuer hotlisting it. We check which it is against your vehicle number, clear the balance or KYC side the same "
  "day, and arrange a replacement if the tag itself is damaged. No visit from {n} is needed."),

 ("How do I check pending e-challans on a {rto} vehicle?",
  "Send us the vehicle number and we look up pending e-challans against it, then tell you what is outstanding and "
  "where it was raised. We can only look a challan up and explain it — we cannot cancel, reduce or waive one, and "
  "nobody legitimately can."),

 ("Do you cover areas outside central {n}?",
  "Yes — we serve all of {n} and the belt around it, including {areas6}. Recharge, KYC, status checks and challan "
  "lookups all happen over WhatsApp, so distance makes no difference."),

 ("Which bank's FASTag should a {n} driver choose?",
  "For a private car it makes very little practical difference — every NETC tag is read at every NETC plaza, "
  "including the ones on {corr1}. What actually matters is whether the recharge route suits you and whether your "
  "documents fit that issuer's KYC. We suggest one based on your vehicle and how you prefer to pay."),

 ("What documents do I need for a FASTag in {n}?",
  "The RC for the vehicle, one clear photo of the vehicle showing its number plate, and an owner ID — Aadhaar, PAN, "
  "driving licence or passport. Commercial vehicles also need the permit and fitness certificate. That is the whole list."),

 ("Do you issue FASTags for commercial vehicles in {n}?",
  "Yes, and the vehicle class is the part worth getting right. Class is set by category and axle count, so a wrongly "
  "classed tag is overcharged at every plaza for as long as it is in use. Send the RC and permit and we confirm the "
  "class before issuing. For several vehicles we set up central recharge and statements you can reconcile."),

 ("What happens if my FASTag has no balance at a plaza near {n}?",
  "The lane rejects the tag and you pay at the booth, at the higher rate, with a queue behind you. Worse, repeated "
  "low-balance rejections are one of the reasons issuers hotlist a tag. On a distance-tolled expressway it is harder "
  "still, because the charge lands at the exit with nowhere to pull over."),

 ("Can I use a {rto} FASTag outside {state}?",
  "Yes. A NETC FASTag is valid at every NETC plaza in the country, whichever state issued it and whichever bank it "
  "came from. Nothing about the tag is tied to {state} — only the vehicle's registration is."),

 ("Is the NHAI annual pass worth it for {n} drivers?",
  "It depends entirely on how many National Highway plaza trips you make in a year. The pass is 3,000 rupees for 200 "
  "trips or one year, and it is only for private, non-commercial cars, jeeps and vans — commercial taxis and goods "
  "vehicles are not eligible. Our pass calculator works it out from your own trip count rather than guessing."),

 ("How do I update FASTag KYC from {n}?",
  "Send the RC and one owner ID on WhatsApp and we complete the update with the issuer. KYC matters more than most "
  "people realise: a tag with a healthy balance and lapsed KYC is declined at the plaza exactly the same way as an "
  "empty one, and the plaza staff cannot tell you which it is."),

 ("My FASTag is damaged — can I get a replacement in {n}?",
  "Yes. If the tag is cracked, peeling or no longer reading despite a good balance and valid KYC, replacement is the "
  "right fix. Send the vehicle number and a photo of the tag if you still have it. If the problem is actually balance "
  "or KYC we will tell you that instead, rather than selling you a tag you do not need."),

 ("Can I move my FASTag to another vehicle?",
  "No. A FASTag is issued against one registration number and is designed to stop working once it is peeled off the "
  "windscreen — that is deliberate, to stop tags being swapped between vehicles. Reusing one gets it hotlisted. A new "
  "vehicle needs a fresh tag against its own RC."),

 ("What does a new FASTag cost in {n}?",
  "The total is made of the tag cost set by the issuing bank, a refundable security deposit, your first recharge which "
  "stays as usable balance, and our service charge. The exact figure depends on the bank and your vehicle class, and "
  "we confirm it before you pay rather than after."),

 ("Do I need a separate FASTag for each of my vehicles?",
  "Yes. Each tag is bound to one registration number and is read off the windscreen it is fixed to. For operators "
  "running several vehicles in {n} we issue in bulk against an RC list, with the class checked per vehicle, and set up "
  "one recharge point for the whole set."),

 ("How do I check my FASTag balance from {n}?",
  "Send your vehicle number on WhatsApp and we check the balance and the tag's status with the issuer — active, "
  "hotlisted or blacklisted, and why. You do not need to know which bank issued it, and you do not need the tag ID."),

 ("What FASTag class will my vehicle be in {n}?",
  "Private cars, jeeps and vans are Class 4. Light commercial vehicles, buses, trucks and multi-axle vehicles run from "
  "Class 5 up to Class 16, decided by category and axle count rather than by size or weight alone. We check it against "
  "the RC before issuing."),

 ("Do you deliver the FASTag in {n} or do I collect it?",
  "Either — tell us the area and we will confirm which is quicker for you. Everything after issuance, including "
  "recharge, KYC, status checks and challan lookups, is handled remotely, so a {n} vehicle never needs a second trip."),

 ("My FASTag deducted the wrong amount near {n}. What can be done?",
  "First we check what class the tag is actually registered as, because a wrongly classed tag is charged at the wrong "
  "rate every single time and that is the usual cause. If the class is right, the deduction has to be disputed with the "
  "issuer, and we will tell you what the plaza receipt needs to show for that to go anywhere."),

 ("Is a FASTag mandatory for driving around {n}?",
  "For using the tolled national highways around {n}, effectively yes — the lanes are cashless and a vehicle without a "
  "working tag pays a penalty rate where cash is accepted at all. Inside the city, on untolled roads, it makes no "
  "difference. It is the moment you join {corr1} that it starts to matter."),
]

# --- prose block variants --------------------------------------------------
CORRIDOR_LEAD = [
 "These are the tolled routes {n} vehicles use most — every one of them runs on FASTag:",
 "{n} drivers meet tolled road on {ncorr} main routes. All of them are FASTag lanes:",
 "Which plaza you pay at depends on the direction you leave {n} in. These are the routes that matter:",
 "The tolled corridors below carry most of {n}'s outbound traffic, and every one of them is cashless:",
]

SERVICES_LEAD = [
 "Everything below is handled for {n} vehicles, most of it without you leaving wherever you are:",
 "The full list, for any vehicle registered in {n}:",
 "Whatever the tag needs — issuing, topping up, fixing or checking — it is on this list:",
 "All of it applies to {n} vehicles, and all of it starts with a vehicle number on WhatsApp:",
]

AREAS_LEAD = [
 "We serve all of {n} and the surrounding belt. A snapshot:",
 "Coverage is the whole of {n}, not a shortlist of neighbourhoods. Some of what that includes:",
 "Anywhere in {n} and the areas around it — including these:",
 "The areas below are a sample, not a boundary. If yours is not listed, we still cover it:",
]

AREAS_PARA = [
 "In practice that means {a1}, {a2} and {a3} are as routine for us as anywhere else in {n} — and because "
 "recharge, KYC, status checks and challan lookups are all handled over WhatsApp, which area you are in "
 "changes nothing about how quickly it gets sorted.",

 "Customers from {areas3} and the rest of {n} get the same service, because almost none of it depends on "
 "where you are. Only an in-person tag collection has a location attached to it; everything else is a message.",

 "Whether you are in {a1}, {a2} or anywhere else across {n}, the process is identical: send the vehicle "
 "number, we tell you what the tag needs, and it is dealt with remotely unless you specifically want to collect in person.",

 "{a1}, {a2}, {a3} — the area makes no practical difference. The only part of this that happens in a physical "
 "place is handing over a tag, and most {n} customers never need that step at all.",
]

CLASS_PARA = [
 "{n} vehicles carry <strong>{rto}</strong> registration. The FASTag you need depends on your vehicle class, not "
 "the city — a private car is Class 4, while trucks and buses run from Class 6 up to Class 16 by axle count. "
 "Send us the RC and we will confirm the correct class before issuing, so you are never charged the wrong toll rate.",

 "Registrations here run on the <strong>{rto}</strong> series, but the series is not what decides your toll. Class "
 "is: Class 4 for a private car, jeep or van, and Class 5 to 16 for commercial vehicles by category and axle count. "
 "A tag issued in the wrong class is overcharged at every plaza on {corr1} for as long as it is in use, which is why "
 "we check the RC first.",

 "You will see <strong>{rto}</strong> on {n} plates, though what actually sets your toll is the vehicle class on the "
 "tag. Cars, jeeps and vans sit in Class 4; everything commercial runs from Class 5 to Class 16 depending on category "
 "and axles. Send the RC across and we confirm it before the tag is issued rather than after you have been billed wrongly.",

 "{n} plates run on the <strong>{rto}</strong> series. Your toll rate, though, comes from the vehicle class — Class 4 "
 "covers private cars, jeeps and vans, and Class 5 through 16 covers commercial vehicles by axle count. Getting this "
 "wrong is the most expensive small mistake in FASTag, so we verify it against the registration every time.",
]

CALLOUT = [
 "<strong>Anywhere in {n}.</strong> Most of what we do — recharge, KYC, status checks, e-challan lookups — is handled "
 "remotely over WhatsApp, so you don't need to visit. Just send your vehicle number.",

 "<strong>No trip required.</strong> Recharge, KYC, status checks and challan lookups for {n} vehicles are all done "
 "over WhatsApp. Send the vehicle number and we will tell you what the tag needs.",

 "<strong>Start with the vehicle number.</strong> That is genuinely all we need to tell you whether a {n} tag is "
 "active, what the balance is, and whether the problem is money, KYC or a hotlist.",

 "<strong>{n}, remotely.</strong> Everything except physically handing over a new tag happens on WhatsApp — top-ups, "
 "KYC, status checks and challan lookups included. Nobody needs to drive anywhere for it.",
]

WHY_US = [
 ["All NETC banks", "Every vehicle class", "Handled on WhatsApp", "Transparent charges"],
 ["Any issuer, any tag", "Class checked against the RC", "No counter visit needed", "Price told up front"],
 ["Works with every NETC bank", "Cars to 16-axle vehicles", "Sorted over chat", "No surprise charges"],
 ["Issuer-agnostic", "Correct class, every time", "Remote by default", "Charges confirmed first"],
]


_PROSE = (("corridor_lead", CORRIDOR_LEAD), ("services_lead", SERVICES_LEAD),
          ("areas_lead", AREAS_LEAD), ("areas_para", AREAS_PARA),
          ("class_para", CLASS_PARA), ("callout", CALLOUT), ("why_us", WHY_US))


def _draw(slug, seed=0):
    """Which variant of each block, and which six pool questions, this city gets."""
    r = _rng(slug, seed)
    d = {"anchor": r.randrange(len(ANCHOR[1])),
         "pool": tuple(sorted(r.sample(range(len(FAQ_POOL)), 6))),
         "shuffle": r.randrange(1 << 30)}
    for k, pool in _PROSE:
        d[k] = r.randrange(len(pool))
    return d


def _overlap(a, b):
    """0-14: how much two cities' drawn content has in common."""
    keys = ("anchor",) + tuple(k for k, _ in _PROSE)
    return sum(a[k] == b[k] for k in keys) + len(set(a["pool"]) & set(b["pool"]))


# Drawing independently per city still leaves the odd colliding pair - two cities
# that happen to roll the same phrasings and overlapping questions, which is how
# bareilly and salem came out 58% alike. Re-roll a city's seed until its draw is
# far enough from every city already assigned. Slug order keeps it deterministic.
MAX_OVERLAP = 6


def _assign():
    chosen, rerolled = {}, 0
    for c in sorted(CITIES, key=lambda x: x["slug"]):
        for seed in range(400):
            d = _draw(c["slug"], seed)
            if all(_overlap(d, o) <= MAX_OVERLAP for o in chosen.values()):
                chosen[c["slug"]] = d
                rerolled += (seed > 0)
                break
        else:
            chosen[c["slug"]] = _draw(c["slug"], 0)
    return chosen, rerolled


_DRAWS, _REROLLED = _assign()


def city_content(c):
    """Deterministic per-city selection of FAQs and prose phrasings."""
    d = _DRAWS[c["slug"]]
    f = _facts(c)
    qa = [(ANCHOR[0].format(**f), ANCHOR[1][d["anchor"]].format(**f))]
    for i in d["pool"]:
        q, a = FAQ_POOL[i]
        qa.append((q.format(**f), a.format(**f)))
    _rnd.Random(d["shuffle"]).shuffle(qa)
    out = {"qa": qa}
    for k, pool in _PROSE:
        v = pool[d[k]]
        out[k] = v if k == "why_us" else v.format(**f)
    return out


BY_SLUG = {c["slug"]: c for c in CITIES}
out = pathlib.Path("cities"); out.mkdir(exist_ok=True)

# Pune keeps its own richer page at /pune.html — keep it in the dataset for
# "nearby" links, but never emit a competing cities/ page for it.
# --- nearby-city graph -----------------------------------------------------
# Hand-written "nearby" lists gave each city 3 outbound links, which left the
# long tail with 1-2 inbound links each (Dehradun had exactly one). Widen every
# list to six using same-state neighbours, then repair: any city still below
# MIN_INBOUND gets appended to the lists of same-state cities until it is not.
TARGET_NEARBY = 6
MIN_INBOUND = 6
MAX_NEARBY = 9


def _build_nearby():
    by_state = collections.OrderedDict()
    for c in CITIES:
        by_state.setdefault(c["state"], []).append(c["slug"])
    allslugs = [c["slug"] for c in CITIES]
    out = {}
    for c in CITIES:
        sl = c["slug"]
        picks = [x for x in c.get("nearby", []) if x in BY_SLUG and x != sl]
        for pool in (by_state[c["state"]], allslugs):
            start = pool.index(sl) + 1 if sl in pool else 0
            ring = pool[start:] + pool[:start]
            for x in ring:
                if len(picks) >= TARGET_NEARBY:
                    break
                if x != sl and x not in picks:
                    picks.append(x)
        out[sl] = picks[:TARGET_NEARBY]

    for _ in range(6):
        indeg = collections.Counter(x for lst in out.values() for x in lst)
        starved = [x for x in allslugs if indeg[x] < MIN_INBOUND]
        if not starved:
            break
        for x in starved:
            need = MIN_INBOUND - indeg[x]
            same = [h for h in by_state[BY_SLUG[x]["state"]] if h != x]
            hosts = [h for h in same + allslugs
                     if h != x and x not in out[h] and len(out[h]) < MAX_NEARBY]
            seen = set()
            hosts = [h for h in hosts if not (h in seen or seen.add(h))]
            hosts.sort(key=lambda h: len(out[h]))
            for h in hosts[:need]:
                out[h].append(x)
                indeg[x] += 1
    return out


NEARBY = _build_nearby()

SKIP_PAGE = {"pune"}
HREF = {"pune": "../pune.html"}

written = 0
for c in CITIES:
    if c["slug"] in SKIP_PAGE:
        continue
    corridor_li = "\n".join(
        f'                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> {x}</li>'
        for x in c["corridors"])
    area_chips = "\n".join(
        f'                <span class="area"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg>{a}</span>'
        for a in c["areas"])
    cards = []
    for n in NEARBY[c["slug"]]:
        o = BY_SLUG.get(n)
        if not o:
            continue
        href = HREF.get(o["slug"], f'fastag-{o["slug"]}.html')
        cards.append(
            f'            <div class="rcard"><div class="ic"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-pin"/></svg></div>'
            f'<h3>{o["name"]}</h3><p>FASTag, recharge, KYC and e-challan help in {o["name"]}.</p>'
            f'<a href="{href}">FASTag in {o["name"]} <svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-arrow-right"/></svg></a></div>')
    title = f"FASTag Service in {c['name']} — New Tag, Recharge, KYC"
    if len(title) > 60:
        title = f"FASTag Service in {c['name']} — Recharge, KYC"
    if len(title) > 60:
        title = f"FASTag Service in {c['name']}"
    desc = (f"FASTag service in {c['name']} ({c['rto']}) — new tag, instant recharge, "
            f"KYC update, status check and e-challan help. WhatsApp {PHONE_D}.")
    if len(desc) > 158:
        desc = (f"FASTag service in {c['name']} — new tag, instant recharge, KYC update, "
                f"status check and e-challan help.")
    cv = city_content(c)
    faq_block, faq_ld = build_faq(c, cv["qa"])
    why_us_li = "\n".join(
        '                    <li><svg class="svgi" aria-hidden="true">'
        '<use href="/assets/icons.svg#i-circle-check"/></svg> ' + x + '</li>'
        for x in cv["why_us"])
    state_href = ('../states/fastag-%s.html' % STATE_SLUG[c["state"]]
                  if c["state"] in MULTI_STATES and c["state"] in STATE_SLUG else 'index.html')
    html_out = PAGE.format(
        title=title, desc=desc,
        provider_ld=(LOCAL_PROVIDER if c["slug"] in LOCAL_BUSINESS_PAGES else ORG_PROVIDER),
        corridor_lead=cv["corridor_lead"], services_lead=cv["services_lead"],
        areas_lead=cv["areas_lead"], areas_para=cv["areas_para"],
        class_para=cv["class_para"], callout=cv["callout"], why_us_li=why_us_li,
        faq_block=faq_block, faq_ld=faq_ld,
        plaza_block=build_plazas(c), extra_block=build_extra(c),
        state_href=state_href,
        name=c["name"], slug=c["slug"], state=c["state"], sc=c["sc"], rto=c["rto"],
        intro=c["intro"], context=c["context"],
        corridor_li=corridor_li, area_chips=area_chips,
        nearby_cards="\n".join(cards),
        area_head=", ".join(c["areas"][:4]),
        name_url=c["name"].replace(" ", "%20"),
        wa=WA, phone_d=PHONE_D)
    (out / f"fastag-{c['slug']}.html").write_text(html_out)
    written += 1

print(f"generated {written} city pages in cities/ ({len(CITIES)} cities in dataset)")
