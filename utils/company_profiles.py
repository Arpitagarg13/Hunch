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
