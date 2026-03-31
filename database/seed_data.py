"""
Seed script — populates AlloyDB with initial crop knowledge and government
scheme data. Run once after applying schema.sql.

Usage:
    python -m database.seed_data
"""

import asyncio
import logging
from database.alloydb_client import AlloyDBClient

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

CROP_KNOWLEDGE: list[dict] = [
    {
        "crop": "rice",
        "category": "disease",
        "title": "Rice Blast (Magnaporthe oryzae)",
        "content": (
            "Rice blast is the most destructive fungal disease of rice, caused by Magnaporthe oryzae. "
            "Symptoms: diamond-shaped lesions with grey centres and brown borders on leaves. "
            "Severe infections cause neck rot, killing the panicle before grain fill. "
            "Management: Use resistant varieties (IR64, Swarna Sub1). Apply tricyclazole or isoprothiolane "
            "at tillering and heading stages. Avoid excess nitrogen fertiliser. Remove infected stubble after harvest."
        ),
        "source": "IRRI Rice Knowledge Bank",
        "country_codes": ["IN", "PH", "VN", "TH", "ID"],
    },
    {
        "crop": "rice",
        "category": "pest",
        "title": "Brown Planthopper (Nilaparvata lugens)",
        "content": (
            "Brown planthopper (BPH) is a serious sucking pest of rice. Adults and nymphs suck phloem sap, "
            "causing 'hopperburn' — plants turn yellow and die in circular patches. "
            "Management: Avoid blanket insecticide applications that kill natural enemies. "
            "Use resistant varieties. Drain fields to disrupt nymph development. "
            "If needed, apply buprofezin or thiamethoxam only at economic threshold (≥10 BPH/hill)."
        ),
        "source": "IRRI Rice Knowledge Bank",
        "country_codes": ["IN", "PH", "VN", "ID"],
    },
    {
        "crop": "tomato",
        "category": "disease",
        "title": "Tomato Early Blight (Alternaria solani)",
        "content": (
            "Early blight causes dark brown circular lesions with concentric rings (target-board pattern) "
            "on older leaves. In severe cases it spreads to stems and fruit, causing yield loss up to 50%. "
            "Management: Remove infected leaves. Apply copper-based fungicides (copper oxychloride) or "
            "mancozeb every 7-10 days during humid weather. Ensure good spacing for air circulation. "
            "Rotate crops — avoid tomato/potato in the same field for 2-3 years."
        ),
        "source": "FAO Plant Production and Protection",
        "country_codes": None,
    },
    {
        "crop": "wheat",
        "category": "disease",
        "title": "Wheat Stem Rust (Puccinia graminis)",
        "content": (
            "Stem rust causes brick-red pustules on stems and leaves. Severe outbreaks can destroy entire crops. "
            "The Ug99 race poses a serious threat to South Asian wheat. "
            "Management: Plant resistant varieties (e.g., HD 2967, PBW 502 in India). "
            "Apply propiconazole or tebuconazole at flag leaf stage. Scout fields regularly. "
            "Report unusual rust outbreaks to local agricultural department immediately."
        ),
        "source": "CIMMYT Wheat Research",
        "country_codes": ["IN", "PK", "BD", "NP"],
    },
    {
        "crop": "general",
        "category": "irrigation",
        "title": "Drip Irrigation for Smallholder Farmers",
        "content": (
            "Drip irrigation delivers water directly to the root zone, saving 30-50% water vs flood irrigation. "
            "Suitable for vegetables, fruits, and spices. Low-cost drip kits (gravity-fed) are available for "
            "as little as USD 50 for 0.1 ha. Key steps: install mainline, lay drip tape, set timer or clay-pot "
            "regulator. Avoid clogging by filtering water. Flush lines weekly. "
            "Best for: tomato, chilli, onion, banana, sugarcane."
        ),
        "source": "IDE International / iDE",
        "country_codes": None,
    },
]

GOVT_SCHEMES: list[dict] = [
    {
        "scheme_id": "IN_PM_KISAN",
        "scheme_name": "PM-KISAN (Pradhan Mantri Kisan Samman Nidhi)",
        "country_code": "IN",
        "benefit": "₹6,000/year direct cash transfer in 3 installments of ₹2,000",
        "eligibility": "All small and marginal farmers with cultivable land. Excludes income tax payers and government employees.",
        "how_to_apply": "Register at pmkisan.gov.in or visit nearest Common Service Centre (CSC). Required documents: Aadhaar card, bank account passbook, and land records (Khasra/Khatauni).",
        "deadline": "Ongoing — no fixed deadline",
        "contact": "PM-KISAN Helpline: 155261 or 011-24300606",
    },
    {
        "scheme_id": "IN_PMFBY",
        "scheme_name": "PMFBY (Pradhan Mantri Fasal Bima Yojana)",
        "country_code": "IN",
        "benefit": "Crop insurance covering losses from drought, flood, hailstorm, pests, and diseases. Premium: 1.5% (Kharif), 2% (Rabi).",
        "eligibility": "All farmers growing notified crops in notified areas. Loanee farmers automatically enrolled.",
        "how_to_apply": "Apply through your bank (if you have crop loan), insurance company, or CSC before the cutoff date for each season.",
        "deadline": "Kharif: July 31 | Rabi: December 31",
        "contact": "State Agriculture Department or National Crop Insurance Portal: pmfby.gov.in",
    },
    {
        "scheme_id": "PH_RCEF",
        "scheme_name": "Rice Competitiveness Enhancement Fund (RCEF)",
        "country_code": "PH",
        "benefit": "Free certified seeds (2 bags/ha), farm machinery subsidy, credit access, and free technical training",
        "eligibility": "Filipino rice farmers with farm size ≤2 hectares. Must be registered with RSBSA (Registry System for Basic Sectors in Agriculture).",
        "how_to_apply": "Register at nearest PhilRice Research Station or DA-Regional Field Office. Bring: valid ID, land title or lease agreement, and RSBSA registration.",
        "deadline": "Ongoing — enrolment per cropping season",
        "contact": "Department of Agriculture: 02-8920-0101 | PhilRice: 044-456-0206",
    },
    {
        "scheme_id": "ID_KUR",
        "scheme_name": "Kredit Usaha Rakyat (KUR) Pertanian",
        "country_code": "ID",
        "benefit": "Subsidised agri-loan up to IDR 500 million at 6% per annum. No collateral required for loans under IDR 100 million.",
        "eligibility": "Indonesian citizens running agricultural micro/small enterprises. Must not have existing NPL loans.",
        "how_to_apply": "Visit BRI, BNI, Mandiri, or other participating banks. Bring: KTP, KK (family card), business proof (land cert or lease), and latest 3-month bank statement.",
        "deadline": "Ongoing",
        "contact": "Bank BRI: 14017 | Ministry of Cooperatives & SMEs: 021-5200364",
    },
]


async def main() -> None:
    client = AlloyDBClient()
    await client.connect()

    logger.info("Seeding crop knowledge base...")
    count = await client.upsert_crop_knowledge(CROP_KNOWLEDGE)
    logger.info(f"  Inserted {count} crop knowledge records.")

    logger.info("Seeding government schemes...")
    count = await client.upsert_govt_scheme(GOVT_SCHEMES)
    logger.info(f"  Inserted {count} government scheme records.")

    await client.close()
    logger.info("Seed complete.")


if __name__ == "__main__":
    asyncio.run(main())
