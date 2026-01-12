from src.llm.client import GroqClient

class VibeTranslator:
    def __init__(self):
        self.client = GroqClient()
    
    def translate_to_keywords(self, user_description):
        """
        Translates a natural language description into music search keywords.
        """
        system_prompt = """
        You are a Music Curator AI. Your goal is to translate abstract, emotional, or visual user descriptions into PRECISE technical music keywords for a vector search engine.
        
        IMPORTANT: The user may speak any language (French, Spanish, etc.). You must ALWAYS output the keywords in ENGLISH, as the database use standard English genre tags.
        
        Output format: Just the keywords, separated by spaces. No introductory text.
        
        Examples:
        - User: "I want to feel like I'm floating in space" -> "ambient space-rock synth pad reverb slow atmospheric"
        - User: "C'est l'apocalypse, je veux tout casser" -> "brutal death metal grindcore chaotic blast-beats heavy aggression"
        - User: "Un truc calme pour lire" -> "calm acoustic piano jazz lo-fi melodic slow"
        """
        
        return self.client.generate(system_prompt, user_description, temperature=0.5)

class Sommelier:
    def __init__(self):
        self.client = GroqClient()
        
    def explain_recommendation(self, user_request, album_data):
        """
        Explains why an album matches the request.
        """
        system_prompt = """
        You are a Music Sommelier. Explain briefly (1 sentence) why this album matches the user's vibe.
        Be poetic but concise.
        """
        
        user_prompt = f"""
        User Request: "{user_request}"
        Token Album: {album_data['title']} by {album_data['artist']}
        Styles: {album_data.get('styles', 'Unknown')}
        Excerpt: {album_data.get('chronique_excerpt', '')}
        """
        
        return self.client.generate(system_prompt, user_prompt, temperature=0.7)
