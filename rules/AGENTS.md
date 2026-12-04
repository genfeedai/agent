# Genfeed

Before you write or generate content for a brand with Genfeed, call `get_context` with `action: brand_context` and `input: {brandId, contentType, platform}`, and follow the `writingRules` it returns. Or let `generate_text` with `action: content` write it. Where your own style or a skill disagrees with a brand rule, the brand rule wins. Do not shorten, reformat or add hashtags to the result beyond what the brand rules ask for.

Follow the `genfeed` skill for everything else. Pick the brand with `get_context` and `action: brands`; never guess a `brandId`. Posts stay drafts until the person agrees in this conversation.
