import os
import httpx

async def search_web(query: str) -> str:
    api_key = os.environ.get("SERPER_API_KEY")
    if not api_key:
        return "System Error: SERPER_API_KEY is not set in the environment."

    url = "https://google.serper.dev/search"
    headers = {
        "X-API-KEY": api_key,
        "Content-Type": "application/json"
    }
    payload = {"q": query, "num": 3}

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(url, headers=headers, json=payload, timeout=15.0)
            
            if response.status_code != 200:
                return f"Search Error: {response.text}"
                
            data = response.json()
            
            # Format the results into a string she can read
            results = []
            for item in data.get("organic", [])[:3]:
                title = item.get("title", "")
                snippet = item.get("snippet", "")
                results.append(f"Title: {title}\nSnippet: {snippet}")
                
            return "\n\n".join(results) if results else "No results found."
            
    except Exception as e:
        return f"Search Exception: {str(e)}"
