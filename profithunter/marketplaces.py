"""Qualitative platform and business-model reference data.

Not a live fee, traffic, or country-eligibility feed. Recheck the linked official
seller documentation before making a business decision.
"""

MARKETPLACES = {
    "Amazon": {
        "platform": "Amazon", "format": "Marketplace", "audience_and_acquisition": "Marketplace search traffic; category and listing competition varies.",
        "seller_costs": "Referral/fulfilment and other fees vary by country, category, and service; enter current applicable rates.",
        "seller_access": "North Macedonia eligibility and payouts: verify with Amazon Seller Central.", "inventory_options": "Merchant fulfilment or eligible fulfilment services.",
        "official_reference": "https://sell.amazon.com/",
    },
    "eBay": {
        "platform": "eBay", "format": "Marketplace", "audience_and_acquisition": "Marketplace search and auction/fixed-price discovery; competition varies by item.",
        "seller_costs": "Final-value and optional fees vary by category and seller location; verify current schedule.",
        "seller_access": "Verify registration, payout, and shipping eligibility for North Macedonia.", "inventory_options": "Seller-fulfilled; seller responsible for listing and fulfilment.",
        "official_reference": "https://www.ebay.com/sellercenter/",
    },
    "Etsy": {
        "platform": "Etsy", "format": "Marketplace", "audience_and_acquisition": "Marketplace discovery for handmade, vintage, and craft-related products.",
        "seller_costs": "Listing, transaction, payment, and optional advertising fees; availability and rates vary by seller location.",
        "seller_access": "Confirm that Etsy Payments and onboarding support the seller's country.", "inventory_options": "Seller-fulfilled; print partners subject to marketplace rules.",
        "official_reference": "https://www.etsy.com/sell",
    },
    "Shopify": {
        "platform": "Shopify", "format": "Hosted independent store", "audience_and_acquisition": "No built-in marketplace demand guarantee; seller must attract traffic.",
        "seller_costs": "Subscription, payment processing, apps, and possible third-party transaction charges; plan and country dependent.",
        "seller_access": "Verify payment provider availability and payouts in North Macedonia.", "inventory_options": "Flexible; seller sources traffic, fulfilment, and support.",
        "official_reference": "https://www.shopify.com/pricing",
    },
    "AliExpress": {
        "platform": "AliExpress", "format": "Retail marketplace / sourcing", "audience_and_acquisition": "Primarily a retail sourcing channel; resale rules and market access differ from seller marketplaces.",
        "seller_costs": "Supplier price, shipping, duties, returns, and delivery risk; not a universal seller commission schedule.",
        "seller_access": "Check local buying, payment, delivery, and resale terms.", "inventory_options": "May support supplier-direct fulfilment; validate reliability and delivery/returns.",
        "official_reference": "https://www.aliexpress.com/",
    },
    "Alibaba": {
        "platform": "Alibaba.com", "format": "B2B sourcing", "audience_and_acquisition": "Supplier discovery rather than a consumer sales marketplace.",
        "seller_costs": "Supplier quotes, minimum order quantities, samples, freight, duties, and payment terms vary.",
        "seller_access": "Buyer onboarding and cross-border trade details require direct verification.", "inventory_options": "Often bulk sourcing; confirm MOQ and fulfilment terms with supplier.",
        "official_reference": "https://www.alibaba.com/",
    },
    "TikTok Shop": {
        "platform": "TikTok Shop", "format": "Social commerce", "audience_and_acquisition": "Content-led discovery; reach and conversion are not guaranteed.",
        "seller_costs": "Commission, payment, creator/affiliate, and promotion terms vary by market and change over time.",
        "seller_access": "Verify supported seller countries and payout requirements before planning around it.", "inventory_options": "Market- and seller-dependent; fulfilment standards apply.",
        "official_reference": "https://seller.tiktokglobalshop.com/",
    },
    "Walmart Marketplace": {
        "platform": "Walmart Marketplace", "format": "Marketplace", "audience_and_acquisition": "Marketplace search traffic; competitive seller onboarding and listing standards.",
        "seller_costs": "Category-dependent referral fees and fulfilment costs; check current official schedule.",
        "seller_access": "Verify eligible countries, business documentation, and payout options.", "inventory_options": "Seller fulfilment or eligible fulfilment programs.",
        "official_reference": "https://marketplace.walmart.com/",
    },
    "Gumroad": {
        "platform": "Gumroad", "format": "Digital products / creator commerce", "audience_and_acquisition": "Direct and platform discovery; creator typically builds an audience.",
        "seller_costs": "Current per-sale and payment fees depend on platform terms; verify before pricing.",
        "seller_access": "Check supported payout country and tax handling for North Macedonia.", "inventory_options": "Digital delivery; no physical stock.",
        "official_reference": "https://gumroad.com/pricing",
    },
    "WooCommerce": {
        "platform": "WooCommerce", "format": "Self-hosted independent store", "audience_and_acquisition": "No built-in marketplace audience; seller manages acquisition and hosting.",
        "seller_costs": "Software core is open source; hosting, extensions, payment, and maintenance can incur costs.",
        "seller_access": "Depends on hosting and payment-provider availability in the seller's country.", "inventory_options": "Flexible; seller handles operations or arranges providers.",
        "official_reference": "https://woocommerce.com/",
    },
}

BUSINESS_MODELS = [
    {"model": "Digital products", "startup_cost": "Low to moderate (creation and distribution)", "operations": "Low fulfilment complexity; support, updates, and promotion remain", "inventory": "None", "risk / caveat": "Demand, IP rights, platform fees, payout-country eligibility, and customer acquisition need validation."},
    {"model": "Affiliate marketing", "startup_cost": "Low (content and distribution)", "operations": "No order fulfilment; requires trustworthy content and ongoing traffic", "inventory": "None", "risk / caveat": "Commission rates and program eligibility can change; revenue depends on audience and attribution."},
    {"model": "Print-on-demand", "startup_cost": "Low (design and samples recommended)", "operations": "Provider handles production/dispatch; seller still handles marketing and customer issues", "inventory": "Usually none held by seller", "risk / caveat": "Per-unit costs, quality, delivery, returns, and country/platform eligibility affect margin."},
    {"model": "Dropshipping", "startup_cost": "Low initial stock cost; variable operating costs", "operations": "Supplier fulfils orders; seller remains responsible for service, refunds, and delivery promises", "inventory": "Usually no warehouse", "risk / caveat": "Supplier reliability, long delivery, import duties, product compliance, and thin margin can make it complex."},
    {"model": "Bulk inventory", "startup_cost": "Higher working capital and storage", "operations": "Purchasing, storage, fulfilment, and returns", "inventory": "Held by seller or fulfilment provider", "risk / caveat": "Unsold stock and cash-flow risk."},
]