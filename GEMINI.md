# Genfeed

Follow `skills/genfeed/SKILL.md`. The hosted server is Streamable HTTP.

Connect to `https://mcp.genfeed.ai/mcp?toolsets=core,scheduler,content,generation,analytics,brand,knowledge,onboarding`.

OAuth is the default. On 401, stop. An API key is an `Authorization: Bearer` header only, never a URL parameter. Do not guess a brand (`get_context` with `action: brands`, then `brandId`) or a channel (`credentialId` from `check_channel` with `action: readiness`; to connect one, `setup_brand` with `action: connect_account`, then poll `check_channel` with `action: connection_status`). Validate with `check_channel` (`action: capabilities`, then `action: validate`, parameters in `input`) before `schedule_release`. `save_post` is a draft tool. A call to `schedule_release` or `control_release` that publishes returns what to confirm and changes nothing; set `confirmed: true` only after the person agrees in this conversation. Local files go through `upload_media` with `action: request` and file details in `input`; transfer bytes using the returned method and headers, then use `action: complete` with `input: {assetId}`. A pending approval is decided in the Genfeed review inbox, never by the agent. Call `get_context` with `action: account` for the credit balance before batch work.

Before you write or generate content for a brand, call `get_context` with `action: brand_context` and `input: {brandId, contentType, platform}` and follow the `writingRules` it returns, or let `generate_text` with `action: content` write it. Where your own style disagrees with a brand rule, the brand rule wins. Do not shorten, reformat or add hashtags beyond what the brand rules ask for.

Before you create a video or image and the person has not named a reference, call get_insights(action=worked) with the format and show what it returns: their own best recent posts and the strongest outliers, each with its numbers. Let the person pick one as the reference. When it finds nothing, say so and offer to continue without a reference. Never copy a reference's footage or words.

Before generating a video or image, call generate_media(action=brief) with the hook, scenes with timing, length, format, reference if any, and the brand kit's requirements, and show the card. Generate nothing until the person presses Generate versions or Generate one. Then make each version with its own generate_media(action=media) call with briefId, call generate_media(action=versions) with the brief id and asset ids, and let the person pick one. For one result, make one. A video of more than one clip is a plan (plan_video, then start_video); a further clip with no approved plan is refused.

A setup check is `get_context` with `action: account` and with `action: brands`, both read-only.
