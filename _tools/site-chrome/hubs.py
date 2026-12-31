"""Hub bars ("in this hub" menus) and which top menu each hub belongs to.
A page gets a hub bar when its path starts with the hub's path."""
HUBS = {
 "/paid-search-japan/": {"name": "Paid search in Japan", "group": "search", "links": [
   ("Start here", "/paid-search-japan/"), ("Click costs", "/paid-search-japan/cpc-japan/"),
   ("Google Ads", "/paid-search-japan/google-ads-japan/"), ("LINEヤフー広告", "/paid-search-japan/yahoo-japan-search-ads/"),
   ("Keywords", "/paid-search-japan/japanese-keyword-research-ppc/"), ("Shopping ads", "/paid-search-japan/google-shopping-ads-japan/"),
   ("Brand keywords", "/paid-search-japan/brand-keyword-bidding/"), ("Audit", "/paid-search-japan/google-ads-audit-checklist/"),
   ("Wasted spend", "/paid-search-japan/wasted-ad-spend/"), ("Agency report", "/paid-search-japan/ppc-agency-report/"),
   ("Structure", "/paid-search-japan/google-ads-account-structure-japan/"), ("B2B", "/paid-search-japan/b2b-search-ads-japan/"),
   ("E-commerce", "/paid-search-japan/ecommerce-search-ads-japan/"), ("Not working?", "/paid-search-japan/listing-ads-not-working/")]},
 "/seo-japan/": {"name": "SEO in Japan", "group": "search", "links": [
   ("Start here", "/seo-japan/"), ("Keywords", "/seo-japan/japanese-keyword-research-seo/"),
   ("Technical", "/seo-japan/technical-seo-japan/"), ("hreflang", "/seo-japan/hreflang-japan/"),
   ("E-commerce", "/seo-japan/ecommerce-seo-japan/"), ("Audit", "/seo-japan/seo-audit-checklist/"),
   ("Traffic drops", "/seo-japan/seo-traffic-drop/"), ("Migrations", "/seo-japan/site-migration-seo/"),
   ("Hiring help", "/seo-japan/seo-agency-japan/"), ("Foreign brands", "/seo-japan/international-seo-japan/"),
   ("Complete guide", "/marketing-intelligence/pages/seo-in-japan.html"), ("Costs", "/marketing-costs-japan/seo-cost-japan/"),
   ("Free audit tool", "/free-tools/seo-ai-audit/")]},
 "/influencer-marketing-japan/": {"name": "Influencer marketing in Japan", "group": "media", "links": [
   ("Start here", "/influencer-marketing-japan/"), ("Basics", "/influencer-marketing-japan/what-is-influencer-marketing/"),
   ("Media kits", "/influencer-marketing-japan/how-to-read-a-media-kit/"), ("Red flags", "/influencer-marketing-japan/media-kit-red-flags/"),
   ("Fake followers", "/influencer-marketing-japan/fake-followers/"), ("Costs", "/influencer-marketing-japan/cost-per-1000-views/"),
   ("Results", "/influencer-marketing-japan/how-to-measure-influencer-marketing/"), ("Rules", "/influencer-marketing-japan/stealth-marketing-rule-japan/"),
   ("PR labels", "/influencer-marketing-japan/how-to-label-sponsored-posts/"), ("Checklist", "/influencer-marketing-japan/media-kit-checklist/")]},
 "/social-media-marketing-japan/": {"name": "Social media marketing in Japan", "group": "media", "links": [
   ("Start here", "/social-media-marketing-japan/"), ("Basics", "/social-media-marketing-japan/what-is-social-media-marketing/"),
   ("Platforms", "/social-media-marketing-japan/social-media-platforms-japan/"), ("Instagram", "/social-media-marketing-japan/instagram-japan/"),
   ("X", "/social-media-marketing-japan/x-twitter-japan/"), ("Goals", "/social-media-marketing-japan/social-media-goals-kpis/"),
   ("Paid social", "/social-media-marketing-japan/what-is-paid-social/"), ("LINEヤフー display", "/social-media-marketing-japan/line-yahoo-display-ads/"),
   ("Results", "/social-media-marketing-japan/how-to-measure-social-media/"), ("Prize rules", "/social-media-marketing-japan/prize-limits-campaigns/"),
   ("In-house or agency", "/social-media-marketing-japan/in-house-vs-agency/")]},
 "/ai-search/": {"name": "AI search library", "group": "search", "links": [
   ("Start here", "/ai-search/"), ("Complete guide", "/ai-search/visibility-guide/"),
   ("How it works", "/ai-search/how-ai-search-engines-work/"), ("Search to AI search", "/ai-search/traditional-search-to-ai-search/"),
   ("SEO vs GEO", "/ai-search/seo-vs-geo-aeo-llmo/"), ("Citations", "/ai-search/citations/"),
   ("Recommendations", "/ai-search/how-ai-recommends-brands/"), ("Entity SEO", "/ai-search/entity-seo-brand-authority/"),
   ("Content", "/ai-search/content-for-ai-search/"), ("Measure", "/ai-search/measure-ai-search-visibility/"),
   ("Share of voice", "/ai-search/share-of-voice/"), ("Strategy", "/ai-search/visibility-strategy/")]},
 "/japan-ecommerce/": {"name": "Japan e-commerce", "group": "ecommerce", "links": [
   ("Start here", "/japan-ecommerce/"), ("Amazon", "/japan-ecommerce/amazon-japan/"),
   ("Rakuten", "/japan-ecommerce/rakuten-ichiba/"), ("Yahoo! Shopping", "/japan-ecommerce/yahoo-shopping/"),
   ("Resale", "/japan-ecommerce/resale-marketplaces/"), ("Temu, SHEIN and others", "/japan-ecommerce/chinese-ecommerce-platforms-japan/"),
   ("Shopify", "/japan-ecommerce/shopify-japan/"), ("Cross-border", "/japan-ecommerce/cross-border-ecommerce-japan/"),
   ("Search ranking", "/japan-ecommerce/amazon-seo-japan/"), ("Retail media", "/japan-ecommerce/retail-media-japan/"),
   ("Amazon Ads", "/japan-ecommerce/amazon-ads-japan/"), ("Rakuten ads", "/japan-ecommerce/rakuten-rpp/"),
   ("Listings", "/japan-ecommerce/product-listing-optimization-japan/"), ("Operations", "/japan-ecommerce/ecommerce-operations-japan/"),
   ("Sale events", "/japan-ecommerce/rakuten-super-sale/"), ("Health check", "/japan-ecommerce/marketplace-audit-checklist/"),
   ("Market size", "/japan-ecommerce/ecommerce-market-japan/"),
   ("Law", "/japan-ecommerce/ecommerce-law-japan/"), ("Agencies", "/japan-ecommerce/ecommerce-agency-japan/"),
   ("Sources", "/japan-ecommerce/sources-and-method/")]},
 "/agency-governance-japan/": {"name": "Agency governance", "group": "budget", "links": [
   ("Five stages", "#stages"), ("Agency types", "#types"), ("Scorecard", "#scorecard"), ("Quote model", "#quote"),
   ("Questions", "#questions"), ("Documents", "#documents"), ("Contract", "#contract"),
   ("Disclosure", "#disclosure"), ("Legal notes", "#legal"), ("Related", "#related")]},
 "/marketing-costs-japan/": {"name": "Marketing costs in Japan", "group": "budget", "links": [
   ("Start here", "/marketing-costs-japan/"), ("Rate card", "/marketing-costs-japan/advertising-rate-card-japan/"),
   ("Sample budgets", "/marketing-costs-japan/sample-marketing-budgets-japan/"), ("Agency fees", "/marketing-costs-japan/how-agencies-charge-japan/"),
   ("Digital", "/marketing-costs-japan/digital-marketing-guide/"), ("Paid ads", "/marketing-costs-japan/paid-ads-japan/"),
   ("Advertising media", "/marketing-costs-japan/paid-media-japan/"), ("TV", "/marketing-costs-japan/tv-advertising-japan/"),
   ("Trains and stations", "/marketing-costs-japan/train-station-advertising-japan/"), ("Measuring results", "/marketing-costs-japan/advertising-results-measurement-japan/"),
   ("Rules", "/marketing-costs-japan/marketing-rules-japan/"), ("FAQ", "/marketing-costs-japan/marketing-cost-faq-japan/")]},
 "/marketing-intelligence/": {"name": "Marketing Intelligence", "group": "japan", "links": [
   ("Start here", "/marketing-intelligence/"), ("Entering Japan", "/marketing-intelligence/pages/how-to-enter-japanese-market.html"),
   ("Customer acquisition", "/marketing-intelligence/pages/customer-acquisition-japan.html"), ("Credibility", "/marketing-intelligence/pages/building-credibility-foreign-company-japan.html"),
   ("SEO in Japan", "/marketing-intelligence/pages/seo-in-japan.html"), ("Fundamentals", "/marketing-intelligence/pages/fundamentals.html"),
   ("Brand", "/marketing-intelligence/pages/brand-intelligence.html"), ("Luxury", "/marketing-intelligence/pages/luxury-strategy.html"),
   ("Product", "/marketing-intelligence/pages/product-intelligence.html"), ("Pricing", "/marketing-intelligence/pages/pricing-strategy.html"),
   ("Consumer psychology", "/marketing-intelligence/pages/consumer-psychology.html"), ("Case studies", "/marketing-intelligence/pages/case-studies.html")]},
 "/free-tools/": {"name": "Free tools", "group": "tools", "links": [
   ("All tools", "/free-tools/"), ("SEO + AI audit", "/free-tools/seo-ai-audit/"),
   ("Keyword research", "/free-tools/keyword-research/"), ("A/B test calculator", "/free-tools/ab-testing-calculator/"),
   ("Incrementality", "/free-tools/marketing-incrementality/")]},
}
