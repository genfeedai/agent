# Genfeed

Before you write or generate content for a brand with Genfeed, call `get_context` with `action: brand_context` and `input: {brandId, contentType, platform}`, and follow the `writingRules` it returns. Or let `generate_text` with `action: content` write it. Where your own style or a skill disagrees with a brand rule, the brand rule wins. Do not shorten, reformat or add hashtags to the result beyond what the brand rules ask for.

Before you create a video or image and the person has not named a reference, call get_insights(action=worked) with the format and show what it returns: their own best recent posts and the strongest outliers, each with its numbers. Let the person pick one as the reference. When it finds nothing, say so and offer to continue without a reference. Never copy a reference's footage or words.

Before generating a video or image, call generate_media(action=brief) with the hook, scenes with timing, length, format, reference if any, and the brand kit's requirements, and show the card. Generate nothing until the person presses Generate versions or Generate one. Then make each version with its own generate_media(action=media) call with briefId, call generate_media(action=versions) with the brief id and asset ids, and let the person pick one. For one result, make one. A video of more than one clip is a plan (plan_video, then start_video); a further clip with no approved plan is refused.

Follow the `genfeed` skill for everything else. Pick the brand with `get_context` and `action: brands`; never guess a `brandId`. Posts stay drafts until the person agrees in this conversation.
