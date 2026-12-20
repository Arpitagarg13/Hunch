"""
Saved company descriptions — shown when Yahoo Finance and Wikipedia can't be reached.
Short, plain-language summaries of what each company does. Edit freely.
Format: "TICKER.NS": {"hq": "...", "website": "...", "about": "..."}
"""

SAVED_PROFILES = {
    # ---------------- Banks ----------------
    "HDFCBANK.NS": {"hq": "Mumbai, Maharashtra", "website": "https://www.hdfcbank.com",
                    "about": "HDFC Bank is India's largest private-sector bank. It offers retail and corporate banking, "
                             "credit cards, home loans and wealth management through one of the country's biggest branch "
                             "networks. It merged with its parent, the housing-finance company HDFC Ltd, in July 2023."},
    "SBIN.NS": {"hq": "Mumbai, Maharashtra", "website": "https://sbi.co.in",
                "about": "State Bank of India is India's largest bank and is majority-owned by the Government of India. "
                         "It serves individuals, businesses and the government with deposits, loans, cards and "
                         "international banking, and owns stakes in SBI Life, SBI Cards and SBI Mutual Fund."},
    "PNB.NS": {"hq": "New Delhi", "website": "https://www.pnbindia.in",
               "about": "Punjab National Bank is one of India's largest government-owned banks. It absorbed Oriental "
                        "Bank of Commerce and United Bank of India in 2020 and serves retail, agricultural, MSME and "
                        "corporate customers across the country."},
    "UNIONBANK.NS": {"hq": "Mumbai, Maharashtra", "website": "https://www.unionbankofindia.co.in",
                     "about": "Union Bank of India is a large government-owned bank. Andhra Bank and Corporation Bank "
                              "were merged into it in 2020, and it offers retail, MSME, agricultural and corporate banking "
                              "across India."},
    "BANKBARODA.NS": {"hq": "Vadodara, Gujarat", "website": "https://www.bankofbaroda.in",
                      "about": "Bank of Baroda is a large government-owned bank with one of the widest international "
                               "presences among Indian banks. Vijaya Bank and Dena Bank were merged into it in 2019."},
    "CANBK.NS": {"hq": "Bengaluru, Karnataka", "website": "https://canarabank.com",
                 "about": "Canara Bank is a large government-owned bank founded in 1906 in Mangaluru. Syndicate Bank "
                          "was merged into it in 2020, and it serves retail, agricultural, MSME and corporate customers."},
    "FEDERALBNK.NS": {"hq": "Aluva, Kerala", "website": "https://www.federalbank.co.in",
                      "about": "Federal Bank is a Kerala-based private-sector bank known for its strong share of "
                               "remittances from Non-Resident Indians. It offers retail, business, agricultural and "
                               "corporate banking across India."},
    "AUBANK.NS": {"hq": "Jaipur, Rajasthan", "website": "https://www.aubank.in",
                  "about": "AU Small Finance Bank started as a vehicle-finance company and became a small finance bank "
                           "in 2017. It lends to small businesses and individuals, especially in semi-urban and rural "
                           "areas, and merged with Fincare Small Finance Bank in 2024."},
    "INDUSINDBK.NS": {"hq": "Mumbai, Maharashtra", "website": "https://www.indusind.com",
                      "about": "IndusInd Bank is a private-sector bank founded in 1994. It is strong in vehicle finance "
                               "and microfinance (through the former Bharat Financial Inclusion) alongside retail and "
                               "corporate banking."},
    "IDFCFIRSTB.NS": {"hq": "Mumbai, Maharashtra", "website": "https://www.idfcfirstbank.com",
                      "about": "IDFC First Bank was formed in 2018 by merging IDFC Bank with the consumer lender Capital "
                               "First. It focuses on retail and small-business loans, deposits and credit cards."},
    "YESBANK.NS": {"hq": "Mumbai, Maharashtra", "website": "https://www.yesbank.in",
                   "about": "Yes Bank is a private-sector bank founded in 2004. After a crisis in 2020 it was rescued "
                            "under an RBI-approved plan led by State Bank of India, and Japan's SMBC later became a major "
                            "shareholder. It offers retail, MSME and corporate banking."},
    "RBLBANK.NS": {"hq": "Mumbai, Maharashtra", "website": "https://www.rblbank.com",
                   "about": "RBL Bank (formerly Ratnakar Bank) was founded in 1943 in Kolhapur. It is a mid-sized "
                            "private bank with a strong credit-card and microfinance business, plus retail, commercial "
                            "and corporate banking."},
    "CUB.NS": {"hq": "Kumbakonam, Tamil Nadu", "website": "https://www.cityunionbank.com",
               "about": "City Union Bank is one of India's oldest private-sector banks, based in Tamil Nadu. It mainly "
                        "lends to small businesses, traders and gold-loan customers in South India."},

    # ---------------- Finance & insurance ----------------
    "BAJFINANCE.NS": {"hq": "Pune, Maharashtra", "website": "https://www.bajajfinserv.in",
                      "about": "Bajaj Finance is one of India's largest non-bank lenders (NBFCs). It offers consumer "
                               "durable loans, personal loans, small-business loans, home loans and fixed deposits to "
                               "millions of customers."},
    "BAJAJFINSV.NS": {"hq": "Pune, Maharashtra", "website": "https://www.bajajfinserv.in",
                      "about": "Bajaj Finserv is the holding company for the Bajaj group's financial businesses: "
                               "lending through Bajaj Finance, and life and general insurance, along with asset "
                               "management and other financial services."},
    "SHRIRAMFIN.NS": {"hq": "Mumbai, Maharashtra", "website": "https://www.shriramfinance.in",
                      "about": "Shriram Finance is a large non-bank lender best known for financing new and used "
                               "commercial vehicles. It also offers MSME, gold, two-wheeler and personal loans."},
    "JIOFIN.NS": {"hq": "Mumbai, Maharashtra", "website": "https://www.jfs.in",
                  "about": "Jio Financial Services was demerged from Reliance Industries in 2023. It is building "
                           "businesses in lending, payments, insurance broking and asset management (with BlackRock)."},
    "BSE.NS": {"hq": "Mumbai, Maharashtra", "website": "https://www.bseindia.com",
               "about": "BSE Ltd runs the Bombay Stock Exchange, Asia's oldest stock exchange, founded in 1875. It earns "
                        "from trading in shares and derivatives, listing fees, the Sensex index and its mutual-fund "
                        "platform."},
    "HDFCLIFE.NS": {"hq": "Mumbai, Maharashtra", "website": "https://www.hdfclife.com",
                    "about": "HDFC Life is one of India's leading private life insurers, selling protection, savings, "
                             "pension and investment-linked policies, largely through HDFC Bank and other partners."},
    "SBILIFE.NS": {"hq": "Mumbai, Maharashtra", "website": "https://www.sbilife.co.in",
                   "about": "SBI Life is a leading private life insurer and a subsidiary of State Bank of India. It sells "
                            "most of its policies through SBI's large branch network."},

    # ---------------- IT ----------------
    "TCS.NS": {"hq": "Mumbai, Maharashtra", "website": "https://www.tcs.com",
               "about": "Tata Consultancy Services is India's largest IT services company and part of the Tata group. "
                        "It provides software, consulting and outsourcing services to large companies worldwide."},
    "INFY.NS": {"hq": "Bengaluru, Karnataka", "website": "https://www.infosys.com",
                "about": "Infosys, founded in 1981, is one of India's largest IT services companies. It helps global "
                         "businesses with digital transformation, cloud, software and consulting."},
    "HCLTECH.NS": {"hq": "Noida, Uttar Pradesh", "website": "https://www.hcltech.com",
                   "about": "HCLTech is a major Indian IT company offering IT services, engineering and R&D services and "
                            "software products to clients around the world."},
    "TECHM.NS": {"hq": "Pune, Maharashtra", "website": "https://www.techmahindra.com",
                 "about": "Tech Mahindra is the Mahindra group's IT services company, with a strong telecom-industry "
                          "focus, offering IT, consulting and business-process services globally."},
    "WIPRO.NS": {"hq": "Bengaluru, Karnataka", "website": "https://www.wipro.com",
                 "about": "Wipro is one of India's large IT services companies, offering consulting, cloud, software "
                          "and business-process services to clients worldwide."},

    # ---------------- Energy, power & metals ----------------
    "RELIANCE.NS": {"hq": "Mumbai, Maharashtra", "website": "https://www.ril.com",
                    "about": "Reliance Industries is one of India's largest companies. It runs oil refining and "
                             "petrochemicals, Jio (telecom and digital services), Reliance Retail, and a growing "
                             "new-energy business."},
    "ONGC.NS": {"hq": "New Delhi", "website": "https://ongcindia.com",
                "about": "Oil and Natural Gas Corporation is a government-owned company and India's largest producer of "
                         "crude oil and natural gas. It also owns stakes in refiners and runs ONGC Videsh overseas."},
    "COALINDIA.NS": {"hq": "Kolkata, West Bengal", "website": "https://www.coalindia.in",
                     "about": "Coal India is a government-owned company and the world's largest coal producer. Most of "
                              "its coal goes to power plants, making it central to India's electricity supply."},
    "NTPC.NS": {"hq": "New Delhi", "website": "https://www.ntpc.co.in",
                "about": "NTPC is India's largest power-generation company and is government-owned. It runs coal, gas, "
                         "hydro and a fast-growing renewable-energy portfolio."},
    "POWERGRID.NS": {"hq": "Gurugram, Haryana", "website": "https://www.powergrid.in",
                     "about": "Power Grid Corporation of India is a government-owned company that builds and runs most "
                              "of the country's inter-state electricity transmission network."},
    "TATASTEEL.NS": {"hq": "Mumbai, Maharashtra", "website": "https://www.tatasteel.com",
                     "about": "Tata Steel is one of the world's major steel makers and part of the Tata group, with large "
                              "plants in India (including Jamshedpur) and operations in Europe."},
    "JSWSTEEL.NS": {"hq": "Mumbai, Maharashtra", "website": "https://www.jsw.in",
                    "about": "JSW Steel is one of India's largest steel producers and part of the JSW Group, with major "
                             "plants in Karnataka, Maharashtra and other states."},
    "HINDALCO.NS": {"hq": "Mumbai, Maharashtra", "website": "https://www.hindalco.com",
                    "about": "Hindalco is the Aditya Birla group's aluminium and copper company. It owns Novelis, one of "
                             "the world's largest makers of rolled aluminium products."},

    # ---------------- Auto & aviation ----------------
    "MARUTI.NS": {"hq": "New Delhi", "website": "https://www.marutisuzuki.com",
                  "about": "Maruti Suzuki is India's largest car maker and is majority-owned by Japan's Suzuki Motor. "
                           "Its popular models include the Swift, Baleno, Brezza and Dzire."},
    "M&M.NS": {"hq": "Mumbai, Maharashtra", "website": "https://www.mahindra.com",
               "about": "Mahindra & Mahindra makes SUVs, commercial vehicles and electric vehicles, and is one of the "
                        "world's biggest tractor makers. It is the flagship of the Mahindra group."},
    "TMPV.NS": {"hq": "Mumbai, Maharashtra", "website": "https://www.tatamotors.com",
                "about": "Tata Motors Passenger Vehicles holds Tata Motors' car and electric-vehicle business and Jaguar "
                         "Land Rover, after the commercial-vehicle business was demerged in 2025."},
    "BAJAJ-AUTO.NS": {"hq": "Pune, Maharashtra", "website": "https://www.bajajauto.com",
                      "about": "Bajaj Auto makes motorcycles, three-wheelers and Chetak electric scooters, and is one of "
                               "India's biggest two-wheeler exporters."},
    "EICHERMOT.NS": {"hq": "New Delhi", "website": "https://www.eicher.in",
                     "about": "Eicher Motors owns Royal Enfield, the classic motorcycle brand, and runs a trucks-and-buses "
                              "joint venture with Volvo (VE Commercial Vehicles)."},
    "INDIGO.NS": {"hq": "Gurugram, Haryana", "website": "https://www.goindigo.in",
                  "about": "InterGlobe Aviation runs IndiGo, India's largest airline by passenger share. It is a "
                           "low-cost carrier flying domestic and international routes."},

    # ---------------- Consumer, FMCG & retail ----------------
    "HINDUNILVR.NS": {"hq": "Mumbai, Maharashtra", "website": "https://www.hul.co.in",
                      "about": "Hindustan Unilever is India's largest consumer-goods company and a subsidiary of "
                               "Unilever. Its brands include Surf Excel, Dove, Lux, Lifebuoy and Brooke Bond."},
    "ITC.NS": {"hq": "Kolkata, West Bengal", "website": "https://www.itcportal.com",
               "about": "ITC is a diversified company: India's biggest cigarette maker, with fast-growing packaged foods "
                        "(Aashirvaad, Sunfeast, Bingo), personal care, paperboards and agri-business."},
    "NESTLEIND.NS": {"hq": "Gurugram, Haryana", "website": "https://www.nestle.in",
                     "about": "Nestlé India is the Indian arm of Nestlé. It makes Maggi noodles, Nescafé coffee, KitKat "
                              "chocolates and milk and nutrition products."},
    "TATACONSUM.NS": {"hq": "Mumbai, Maharashtra", "website": "https://www.tataconsumer.com",
                      "about": "Tata Consumer Products is the Tata group's food and beverage company, with brands such as "
                               "Tata Tea, Tetley, Tata Salt and Tata Sampann, and a coffee joint venture with Starbucks."},
    "DABUR.NS": {"hq": "Ghaziabad, Uttar Pradesh", "website": "https://www.dabur.com",
                 "about": "Dabur is one of India's oldest consumer-goods companies, focused on Ayurvedic and natural "
                          "products such as Dabur Chyawanprash, Real juices, Vatika and Dabur Red toothpaste."},
    "ASIANPAINT.NS": {"hq": "Mumbai, Maharashtra", "website": "https://www.asianpaints.com",
                      "about": "Asian Paints is India's largest paint company, making decorative paints for homes and "
                               "industrial coatings, and selling home décor such as kitchens and bath fittings."},
    "TITAN.NS": {"hq": "Bengaluru, Karnataka", "website": "https://www.titancompany.in",
                 "about": "Titan Company, a Tata group company, sells jewellery (Tanishq), watches (Titan, Fastrack) "
                          "and eyewear (Titan Eye+)."},
    "TRENT.NS": {"hq": "Mumbai, Maharashtra", "website": "https://www.trentlimited.com",
                 "about": "Trent is the Tata group's retail company, running the Westside and Zudio fashion chains and "
                          "Star grocery stores."},
    "ETERNAL.NS": {"hq": "Gurugram, Haryana", "website": "https://www.eternal.com",
                   "about": "Eternal (formerly Zomato) runs the Zomato food-delivery app, Blinkit quick-commerce "
                            "grocery delivery, the District going-out app and Hyperpure supplies for restaurants."},

    # ---------------- Infrastructure, cement & conglomerates ----------------
    "LT.NS": {"hq": "Mumbai, Maharashtra", "website": "https://www.larsentoubro.com",
              "about": "Larsen & Toubro is India's largest engineering and construction company. It builds "
                       "infrastructure, factories and defence equipment, and also owns IT businesses."},
    "ADANIENT.NS": {"hq": "Ahmedabad, Gujarat", "website": "https://www.adanienterprises.com",
                    "about": "Adani Enterprises is the Adani group's flagship company, which starts new businesses such as "
                             "airports, roads, green hydrogen, data centres and mining."},
    "ADANIPORTS.NS": {"hq": "Ahmedabad, Gujarat", "website": "https://www.adaniports.com",
                      "about": "Adani Ports and SEZ is India's largest private port operator, running Mundra and many "
                               "other ports, along with logistics and special economic zones."},
    "ULTRACEMCO.NS": {"hq": "Mumbai, Maharashtra", "website": "https://www.ultratechcement.com",
                      "about": "UltraTech Cement, part of the Aditya Birla group, is India's largest cement maker."},
    "GRASIM.NS": {"hq": "Mumbai, Maharashtra", "website": "https://www.grasim.com",
                  "about": "Grasim Industries is an Aditya Birla group flagship. It makes viscose fibre and chemicals, runs "
                           "Birla Opus paints, and is the parent of UltraTech Cement and Aditya Birla Capital."},
    "BEL.NS": {"hq": "Bengaluru, Karnataka", "website": "https://bel-india.in",
               "about": "Bharat Electronics is a government-owned defence electronics company. It makes radars, "
                        "communication systems, electronic warfare equipment and missile systems for India's armed forces."},

    # ---------------- Healthcare & pharma ----------------
    "SUNPHARMA.NS": {"hq": "Mumbai, Maharashtra", "website": "https://www.sunpharma.com",
                     "about": "Sun Pharmaceutical is India's largest drug maker, selling generic and specialty medicines "
                              "in India, the US and other markets."},
    "CIPLA.NS": {"hq": "Mumbai, Maharashtra", "website": "https://www.cipla.com",
                 "about": "Cipla is a major Indian pharmaceutical company, known for respiratory medicines and "
                          "affordable generics sold in India, the US and Africa."},
    "DRREDDY.NS": {"hq": "Hyderabad, Telangana", "website": "https://www.drreddys.com",
                   "about": "Dr. Reddy's Laboratories is a Hyderabad-based drug maker selling generic medicines, active "
                            "ingredients and biosimilars in India, the US, Russia and Europe."},
    "APOLLOHOSP.NS": {"hq": "Chennai, Tamil Nadu", "website": "https://www.apollohospitals.com",
                      "about": "Apollo Hospitals runs one of India's largest private hospital chains, along with Apollo "
                               "pharmacies, diagnostics and the Apollo 24|7 digital health platform."},
    "MAXHEALTH.NS": {"hq": "New Delhi", "website": "https://www.maxhealthcare.in",
                     "about": "Max Healthcare runs one of India's largest private hospital networks, mostly in North "
                              "India and the Delhi region."},

    # ---------------- Telecom ----------------
    "BHARTIARTL.NS": {"hq": "New Delhi", "website": "https://www.airtel.in",
                      "about": "Bharti Airtel is one of India's largest telecom companies, offering mobile, home "
                               "broadband, DTH and enterprise services, with operations in Africa too."},
}


# Shorter one-line summaries for the sector-basket stocks (headquarters and website come from Yahoo when available)
_SHORT = {
    # Banks & finance
    "BANKINDIA": "Bank of India is a large government-owned bank serving retail, agricultural, MSME and corporate customers in India and abroad.",
    "INDIANB": "Indian Bank is a government-owned bank; Allahabad Bank was merged into it in 2020.",
    "MAHABANK": "Bank of Maharashtra is a government-owned bank with a strong presence in Maharashtra, serving retail and MSME customers.",
    "UJJIVANSFB": "Ujjivan Small Finance Bank grew out of a microfinance lender and serves low- and middle-income customers and small businesses.",
    "EQUITASBNK": "Equitas Small Finance Bank lends to small businesses, vehicle buyers and micro-borrowers, mainly in South India.",
    "JSFB": "Jana Small Finance Bank lends to small businesses and individuals, with roots in microfinance.",
    "SURYODAY": "Suryoday Small Finance Bank focuses on microfinance and loans to small businesses and individuals.",
    "UTKARSHBNK": "Utkarsh Small Finance Bank serves microfinance and small-business customers, mainly in North and East India.",
    "CHOLAFIN": "Cholamandalam Investment and Finance, part of the Murugappa group, lends for vehicles, homes and small businesses.",
    "MUTHOOTFIN": "Muthoot Finance is India's largest gold-loan company, lending against customers' gold jewellery.",
    "SBICARD": "SBI Cards is one of India's largest credit-card issuers and a subsidiary of State Bank of India.",
    "LICHSGFIN": "LIC Housing Finance is one of India's largest home-loan companies, promoted by Life Insurance Corporation of India.",
    "ICICIPRULI": "ICICI Prudential Life Insurance is a leading private life insurer, a joint venture of ICICI Bank and Prudential plc.",
    "LICI": "Life Insurance Corporation of India is the country's largest life insurer and is majority-owned by the government.",
    "ICICIGI": "ICICI Lombard is one of India's largest private general insurers, covering motor, health, home and business risks.",
    "STARHEALTH": "Star Health and Allied Insurance is India's largest standalone health insurer.",
    "NIACL": "The New India Assurance Company is a government-owned general insurer, one of the largest in India.",
    "GICRE": "General Insurance Corporation of India (GIC Re) is a government-owned reinsurer that insures other insurance companies.",
    "MCX": "Multi Commodity Exchange is India's main commodity derivatives exchange, trading gold, silver, crude oil and more.",
    "CDSL": "Central Depository Services (CDSL) holds investors' shares in electronic form and runs demat accounts through brokers.",
    "CAMS": "Computer Age Management Services (CAMS) handles record-keeping and transactions for mutual funds.",
    "ANGELONE": "Angel One is one of India's largest stockbrokers, serving retail investors through its trading app.",
    "HDFCAMC": "HDFC Asset Management Company manages HDFC Mutual Fund, one of India's largest fund houses.",
    "NAM-INDIA": "Nippon Life India Asset Management runs Nippon India Mutual Fund and is majority-owned by Japan's Nippon Life.",
    "KFINTECH": "KFin Technologies provides registrar and record-keeping services to mutual funds and listed companies.",
    # Technology
    "LTM": "LTM (formerly LTIMindtree) is a large IT services company from the Larsen & Toubro group, formed by merging L&T Infotech and Mindtree.",
    "PERSISTENT": "Persistent Systems is a mid-sized IT company focused on software product engineering and digital services.",
    "COFORGE": "Coforge is an IT services company serving banking, insurance and travel clients.",
    "MPHASIS": "Mphasis is an IT services company with a strong focus on banking and financial-services clients.",
    "KPITTECH": "KPIT Technologies builds software for car makers, including electric-vehicle and autonomous-driving systems.",
    "OFSS": "Oracle Financial Services Software, majority-owned by Oracle, sells core-banking software such as Flexcube.",
    "TATAELXSI": "Tata Elxsi is a Tata group company providing design and engineering services for automotive, media and healthcare.",
    "LTTS": "L&T Technology Services offers engineering and R&D services for mobility, industrial and technology companies.",
    "HEXT": "Hexaware Technologies is an IT services company focused on automation, cloud and digital services.",
    "CYIENT": "Cyient provides engineering, design and technology services for aerospace, rail, utilities and telecom.",
    "SONATSOFTW": "Sonata Software is an IT services company with a strong Microsoft-technology practice.",
    "BSOFT": "Birlasoft, part of the CK Birla group, provides IT services, including enterprise software implementation.",
    "ZENSARTECH": "Zensar Technologies, an RPG group company, provides digital and IT services.",
    "MASTEK": "Mastek is an IT services company serving government, retail and healthcare clients, especially in the UK.",
    "INTELLECT": "Intellect Design Arena builds software products for banks and insurers.",
    "HAPPSTMNDS": "Happiest Minds Technologies provides digital-transformation and IT services.",
    "NEWGEN": "Newgen Software sells software for process automation and document management, mainly to banks and governments.",
    "SWIGGY": "Swiggy runs a food-delivery app and Instamart, a quick-commerce grocery delivery service.",
    "NYKAA": "FSN E-Commerce runs Nykaa, an online and offline retailer of beauty and fashion products.",
    "PAYTM": "One 97 Communications runs Paytm, a digital payments and financial-services app.",
    "POLICYBZR": "PB Fintech runs Policybazaar, an online insurance marketplace, and Paisabazaar for loans and cards.",
    "NAUKRI": "Info Edge runs Naukri.com and other online classifieds such as 99acres, Jeevansathi and Shiksha.",
    "IDEA": "Vodafone Idea is one of India's three private mobile operators, formed by merging Vodafone India and Idea Cellular.",
    "INDUSTOWER": "Indus Towers owns and leases mobile-phone towers to telecom operators across India.",
    "TATACOMM": "Tata Communications provides global network, internet and cloud services to businesses.",
    "HFCL": "HFCL makes optical-fibre cables and telecom equipment.",
    "TEJASNET": "Tejas Networks, a Tata group company, designs and makes telecom and networking equipment.",
    # Consumer
    "BRITANNIA": "Britannia Industries makes biscuits, bread, cakes and dairy products under brands like Good Day and Marie Gold.",
    "GODREJCP": "Godrej Consumer Products makes household and personal-care products such as Good Knight, Cinthol and hair colours.",
    "VBL": "Varun Beverages is PepsiCo's largest bottling partner outside the US, making and selling Pepsi drinks.",
    "MARICO": "Marico makes consumer products such as Parachute coconut oil, Saffola edible oils and hair-care brands.",
    "COLPAL": "Colgate-Palmolive (India) is the leading toothpaste maker in India.",
    "EMAMILTD": "Emami makes personal-care and Ayurvedic products such as Navratna oil, Boroplus and Zandu.",
    "PATANJALI": "Patanjali Foods (formerly Ruchi Soya) makes edible oils and packaged foods, including Patanjali-brand products.",
    "RADICO": "Radico Khaitan is one of India's largest liquor makers, known for Magic Moments vodka and 8PM whisky.",
    "UBL": "United Breweries, controlled by Heineken, makes Kingfisher, India's best-selling beer brand.",
    "JYOTHYLAB": "Jyothy Labs makes household products such as Ujala fabric whitener, Exo dishwash and Maxo.",
    "BIKAJI": "Bikaji Foods makes traditional Indian snacks such as bhujia, namkeen and sweets.",
    "HAVELLS": "Havells India makes electrical goods such as switches, wires, fans, lighting and Lloyd appliances.",
    "VOLTAS": "Voltas, a Tata group company, is a leading air-conditioner brand and also does cooling projects.",
    "DIXON": "Dixon Technologies is a contract manufacturer making phones, TVs, appliances and lighting for other brands.",
    "CROMPTON": "Crompton Greaves Consumer Electricals makes fans, pumps, lighting and small appliances.",
    "BLUESTARCO": "Blue Star makes air conditioners and commercial refrigeration and does cooling projects.",
    "WHIRLPOOL": "Whirlpool of India makes refrigerators, washing machines and other home appliances.",
    "POLYCAB": "Polycab India is India's largest maker of wires and cables and also sells fans and electricals.",
    "DMART": "Avenue Supermarts runs DMart, a chain of value-priced supermarkets selling groceries and household goods.",
    "KALYANKJIL": "Kalyan Jewellers runs one of India's largest jewellery-store chains.",
    "PAGEIND": "Page Industries makes and sells Jockey innerwear and Speedo swimwear in India.",
    "BATAINDIA": "Bata India is one of India's largest footwear retailers.",
    "METROBRAND": "Metro Brands runs footwear stores such as Metro Shoes, Mochi and Crocs outlets.",
    "VMART": "V-Mart Retail runs value-fashion stores in smaller towns and cities.",
    # Healthcare
    "DIVISLAB": "Divi's Laboratories makes active pharmaceutical ingredients and custom chemicals for global drug makers.",
    "TORNTPHARM": "Torrent Pharmaceuticals makes branded medicines, strong in heart, diabetes and nervous-system therapies.",
    "ZYDUSLIFE": "Zydus Lifesciences (formerly Cadila Healthcare) makes generic and specialty medicines, vaccines and wellness products.",
    "LUPIN": "Lupin is a major Indian drug maker selling generic and branded medicines in India and the US.",
    "MANKIND": "Mankind Pharma makes affordable branded medicines and consumer products such as Manforce and Prega News.",
    "AUROPHARMA": "Aurobindo Pharma makes generic medicines and ingredients, with large sales in the US and Europe.",
    "ALKEM": "Alkem Laboratories makes branded generic medicines, strong in anti-infectives and pain relief.",
    "GLENMARK": "Glenmark Pharmaceuticals makes branded and generic medicines, strong in respiratory and skin care.",
    "BIOCON": "Biocon is a biotechnology company making biosimilars, insulins and generic medicines.",
    "IPCALAB": "Ipca Laboratories makes medicines and ingredients, known for anti-malarial and pain-relief drugs.",
    "LAURUSLABS": "Laurus Labs makes active ingredients and finished medicines, including HIV drugs, and does contract manufacturing.",
    "AJANTPHARM": "Ajanta Pharma makes branded generic medicines for India, Asia, Africa and the US.",
    "GRANULES": "Granules India makes high-volume medicine ingredients and finished doses such as paracetamol and metformin.",
    "FORTIS": "Fortis Healthcare runs a large chain of private hospitals and Agilus diagnostic labs.",
    "NH": "Narayana Health (Narayana Hrudayalaya) runs affordable multi-specialty hospitals, known for cardiac care.",
    "MEDANTA": "Global Health runs Medanta hospitals, a chain of large multi-specialty hospitals in North India.",
    "KIMS": "Krishna Institute of Medical Sciences runs multi-specialty hospitals, mainly in Andhra Pradesh and Telangana.",
    "RAINBOW": "Rainbow Children's Medicare runs hospitals specialising in children's and women's care.",
    "METROPOLIS": "Metropolis Healthcare runs a chain of diagnostic labs and sample-collection centres.",
    # Industry
    "TMCV": "Tata Motors (commercial vehicles) makes trucks, buses and small cargo vehicles, listed separately after the 2025 demerger.",
    "HEROMOTOCO": "Hero MotoCorp is one of the world's largest two-wheeler makers, known for the Splendor motorcycle.",
    "TVSMOTOR": "TVS Motor makes motorcycles, scooters (including iQube electric) and three-wheelers, and owns Norton.",
    "BOSCHLTD": "Bosch Ltd is the Indian arm of Germany's Bosch, making auto parts such as fuel-injection systems.",
    "MOTHERSON": "Samvardhana Motherson makes car parts such as wiring harnesses, mirrors and bumpers for global car makers.",
    "BHARATFORG": "Bharat Forge makes forged parts for vehicles and industry, and is growing in defence and aerospace.",
    "UNOMINDA": "Uno Minda makes auto parts such as switches, lighting and EV components.",
    "SONACOMS": "Sona BLW Precision Forgings makes driveline parts and motors for vehicles, including EVs.",
    "EXIDEIND": "Exide Industries is a leading maker of lead-acid batteries for vehicles and industry, now expanding into lithium-ion.",
    "MRF": "MRF is one of India's largest tyre makers and has one of the highest share prices on the market.",
    "APOLLOTYRE": "Apollo Tyres makes tyres for cars, trucks and two-wheelers, with plants in India and Europe.",
    "HAL": "Hindustan Aeronautics is a government-owned company that builds fighter jets, helicopters and aircraft engines.",
    "SIEMENS": "Siemens Ltd is the Indian arm of Germany's Siemens, making automation, mobility and infrastructure equipment.",
    "ABB": "ABB India is the Indian arm of ABB, making electrification, automation and robotics equipment.",
    "BHEL": "Bharat Heavy Electricals is a government-owned maker of power-plant equipment, transmission and rail products.",
    "CGPOWER": "CG Power and Industrial Solutions, part of the Murugappa group, makes motors, transformers and switchgear.",
    "MAZDOCK": "Mazagon Dock Shipbuilders is a government-owned shipyard building submarines and warships for the Indian Navy.",
    "DLF": "DLF is one of India's largest real-estate developers, with homes, offices and malls, mostly in the Delhi region.",
    "LODHA": "Lodha Developers (formerly Macrotech Developers) builds homes and offices, mainly in Mumbai and Pune.",
    "GODREJPROP": "Godrej Properties is the Godrej group's real-estate developer, building homes across major Indian cities.",
    "OBEROIRLTY": "Oberoi Realty develops premium homes, offices and malls in Mumbai.",
    "PRESTIGE": "Prestige Estates develops homes, offices, malls and hotels, mainly in Bengaluru and South India.",
    "PHOENIXLTD": "The Phoenix Mills owns and runs large shopping malls such as Phoenix Palladium and Phoenix Marketcity.",
    "BRIGADE": "Brigade Enterprises develops homes, offices, malls and hotels, mainly in Bengaluru.",
    "SOBHA": "Sobha builds homes and contract projects, known for doing its own construction and design in-house.",
    "SUNTECK": "Sunteck Realty develops homes in Mumbai, from luxury to affordable projects.",
    "MAHLIFE": "Mahindra Lifespace Developers is the Mahindra group's real-estate company, building homes and industrial parks.",
    "ANANTRAJ": "Anant Raj develops homes and commercial property in the Delhi region and is expanding into data centres.",
    "KOLTEPATIL": "Kolte-Patil Developers builds homes, mainly in Pune.",
    "SHREECEM": "Shree Cement is one of India's largest cement makers, known for low-cost production.",
    "AMBUJACEM": "Ambuja Cements, part of the Adani group, is one of India's largest cement makers.",
    "ACC": "ACC is a major cement maker and part of the Adani group through Ambuja Cements.",
    "DALBHARAT": "Dalmia Bharat makes cement, with plants mainly in South and East India.",
    "JKCEMENT": "JK Cement makes grey and white cement and wall putty.",
    "RAMCOCEM": "The Ramco Cements makes cement, mainly for South Indian markets.",
    "VEDL": "Vedanta is a natural-resources company producing zinc, aluminium, oil and gas, iron ore and copper.",
    "JINDALSTEL": "Jindal Steel makes steel and runs plants in Chhattisgarh and Odisha.",
    "SAIL": "Steel Authority of India is a government-owned steel maker with plants such as Bhilai and Bokaro.",
    "NMDC": "NMDC is a government-owned company and India's largest iron-ore miner.",
    "HINDZINC": "Hindustan Zinc, a Vedanta group company, is one of the world's largest zinc producers and a major silver producer.",
    "PIDILITIND": "Pidilite Industries makes adhesives and construction chemicals, best known for Fevicol and M-Seal.",
    "SRF": "SRF makes speciality chemicals, refrigerant gases, packaging films and technical textiles.",
    "DEEPAKNTR": "Deepak Nitrite makes chemicals such as phenol and acetone used by other industries.",
    "AARTIIND": "Aarti Industries makes speciality chemicals used in pharma, agrochemicals and dyes.",
    "NAVINFLUOR": "Navin Fluorine International makes fluorine-based chemicals and refrigerant gases.",
    "TATACHEM": "Tata Chemicals is one of the world's largest soda-ash makers and part of the Tata group.",
    "PIIND": "PI Industries makes agrochemicals and does custom chemical manufacturing for global companies.",
    "UPL": "UPL is one of the world's largest makers of crop-protection products and seeds.",
    # Energy
    "IOC": "Indian Oil Corporation is a government-owned company and India's largest oil refiner and fuel retailer.",
    "BPCL": "Bharat Petroleum is a government-owned oil refiner and fuel retailer.",
    "HINDPETRO": "Hindustan Petroleum (HPCL) refines oil and sells fuel, and is majority-owned by ONGC.",
    "GAIL": "GAIL is a government-owned company and India's largest natural-gas transmission and marketing company.",
    "OIL": "Oil India is a government-owned company that explores for and produces crude oil and natural gas, mainly in Assam.",
    "PETRONET": "Petronet LNG imports liquefied natural gas and runs India's largest LNG import terminal at Dahej.",
    "TATAPOWER": "Tata Power generates and distributes electricity and is growing in solar, rooftop solar and EV charging.",
    "ADANIPOWER": "Adani Power is one of India's largest private thermal power producers.",
    "ADANIGREEN": "Adani Green Energy builds and runs large solar and wind power plants.",
    "JSWENERGY": "JSW Energy generates power from thermal, hydro, wind and solar plants.",
    "NHPC": "NHPC is a government-owned company and India's largest hydro-power producer.",
    "TORNTPOWER": "Torrent Power generates and distributes electricity, mainly in Gujarat, Maharashtra and Uttar Pradesh.",
}
SAVED_PROFILES.update({f"{k}.NS": {"about": v} for k, v in _SHORT.items() if f"{k}.NS" not in SAVED_PROFILES})
