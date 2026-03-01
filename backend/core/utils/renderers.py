"""
Standard JSON renderer — wraps all API responses in the standard envelope.
{
    "success": true,
    "message": "",
    "data": { ... },
    "meta": { ... }
}
"""
from rest_framework.renderers import JSONRenderer


class StandardJSONRenderer(JSONRenderer):
    """Ensures every API response follows the standard CRM response format."""

    def render(self, data, accepted_media_type=None, renderer_context=None):
        response = renderer_context.get("response") if renderer_context else None

        # If data is already in our standard format, pass through
        if isinstance(data, dict) and "success" in data:
            return super().render(data, accepted_media_type, renderer_context)

        # Determine success from status code
        status_code = response.status_code if response else 200
        success = 200 <= status_code < 300

        # Extract pagination meta if present
        meta = {}
        if isinstance(data, dict) and "results" in data:
            meta = {
                "count": data.get("count"),
                "next": data.get("next"),
                "previous": data.get("previous"),
                "page_size": len(data.get("results", [])),
            }
            data = data["results"]

        wrapped = {
            "success": success,
            "message": "" if success else "An error occurred.",
            "data": data,
            "meta": meta,
        }

        return super().render(wrapped, accepted_media_type, renderer_context)
