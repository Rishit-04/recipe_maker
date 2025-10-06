from dotenv import load_dotenv
import os
from azure.ai.vision.imageanalysis import ImageAnalysisClient
from azure.core.credentials import AzureKeyCredential
from openai import AzureOpenAI
import streamlit as st
from azure.core.exceptions import HttpResponseError
import azure.cognitiveservices.speech as speech_rec

# Load environment variables
load_dotenv()

# Initialize Azure OpenAI client
azure_oai_endpoint = os.getenv("AZURE_OAI_ENDPOINT")
azure_oai_key = os.getenv("AZURE_OAI_KEY")
azure_oai_deployment = os.getenv("AZURE_OAI_DEPLOYMENT")

client = AzureOpenAI(
    azure_endpoint=azure_oai_endpoint,
    api_key=azure_oai_key,
    api_version="2024-02-15-preview"
)

# Initialize Azure Speech client


def get_recipe(ingredients):
    try:
        prompt_text = f"Here are the ingredients I have: {ingredients}. Can you suggest a recipe that I can make using these ingredients?"

        response = client.chat.completions.create(
            model=azure_oai_deployment,
            temperature=0.5,
            max_tokens=500,
            messages=[
                {"role": "system", "content": "You are a professional chef providing recipes."},
                {"role": "user", "content": prompt_text}
            ]
        )

        generated_text = response.choices[0].message.content
        return generated_text

    except HttpResponseError as http_ex:
        return f"HTTP error during recipe generation: {http_ex.message}"
    except Exception as ex:
        return f"Error during recipe generation: {ex}"



def text_to_speech(ingredients):
    try:
        prompt_text = f"Here are the ingredients I have: {ingredients}. Can you suggest a recipe that I can make using these ingredients?"

        response = client.chat.completions.create(
            model=azure_oai_deployment,
            temperature=0.5,
            max_tokens=500,
            messages=[
                {"role": "system", "content": "You are a professional chef providing recipes."},
                {"role": "user", "content": prompt_text}
            ]
        )

        generated_text = response.choices[0].message.content
        st.write(generated_text)

    except HttpResponseError as http_ex:
        return f"HTTP error during recipe generation: {http_ex.message}"
    except Exception as ex:
        return f"Error during recipe generation: {ex}"
    
    ai_key = os.getenv('SPEECH_KEY')
    ai_region = os.getenv('SPEECH_REGION')

     
    speech_config = speech_rec.SpeechConfig(ai_key, ai_region)

    #Choosing Voice for output and Creating Speech Synthesizer for spoken Output
    speech_config.speech_synthesis_voice_name = "en-GB-RyanNeural"
    audio_config = speech_rec.audio.AudioOutputConfig(filename="Audio/output.wav")
    
    #Calling Function To Generate Output Audio
    speech_synthesizer = speech_rec.SpeechSynthesizer(speech_config=speech_config, audio_config=audio_config)
    result = speech_synthesizer.speak_text_async(generated_text).get()

    if result.reason == speech_rec.ResultReason.SynthesizingAudioCompleted:
        st.success("Speech synthesis completed successfully.")
    elif result.reason == speech_rec.ResultReason.Canceled:
        st.error("Speech synthesis canceled: {}".format(result.cancellation_details.reason))


# Streamlit application
def main():
    st.title("Recipe Suggestion App")
    
    ingredients = st.text_input("Enter your ingredients (comma-separated):")
    recip_but = st.button("Get Recipe")
    narrate = st.toggle("Produce Narration")

    if recip_but == True and narrate == False:
        if ingredients:
            recipe = get_recipe(ingredients)
            st.subheader("Suggested Recipe:")
            st.write(recipe)
            
            
            

            # Add a button to listen to the recipe
    if narrate == True and recip_but == True:
        
        text_to_speech(ingredients)
        audio_file = open('Audio/output.wav','rb')
        audio = audio_file.read()
        st.audio(audio, format='audio/ogg')


    elif narrate == False and recip_but == False:
        st.warning("Please enter at least one ingredient.")

if __name__ == "__main__":
    main()
