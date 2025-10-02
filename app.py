import streamlit as st
import requests
import re

st.set_page_config(page_title="Food Nutrition Dashboard",layout="centered")
st.title("Ai based Food Nutrition Analyzer")

#Input
food_item = st.text_input("Enter a food item")

if st.button("Analyze"):
    if not food_item.strip():
        st.warning("Please enter a food item.")
    else:
        try:
            #Backend FastAPI call
            url = f"http://127.0.0.1:8000/analyze/{food_item}"
            res = requests.get(url)

            if res.status_code == 200:
                data = res.json()
                nutrition_text = data["nutrition_info"]

                #Display Raw Info
                st.subheader(f"Nutrition info for :{food_item.capitalize()}")
                st.write(nutrition_text)

                # Extract Macros safely
                def extract_macro(pattern, text):
                    match = re.search(pattern, text, re.IGNORECASE)
                    if match:
                        try:
                            return float(match.group(1))
                        except:
                            return 0
                    return 0

                protein = extract_macro(r"Protein.*?(\d+\.?\d*)\s?(?:g|grams)", nutrition_text)
                fat = extract_macro(r"Fat.*?(\d+\.?\d*)\s?(?:g|grams)", nutrition_text)
                carbs = extract_macro(r"(?:Carbs|Carbohydrates).*?(\d+\.?\d*)\s?(?:g|grams)", nutrition_text)
                fiber = extract_macro(r"(?:Fiber|Dietary Fiber).*?(\d+\.?\d*)\s?(?:g|grams)", nutrition_text)

                #Barchart
                st.markdown("### Marconutrient Breakdown")
                st.bar_chart(
                    {
                        "Grams":{
                            "Protien":protein,
                            "Fat":fat,
                            "Carbs":carbs,
                            "Fiber":fiber
                        }
                    }
                )

                #Health score
                score = 0
                if fiber >=3: score+=1
                if protein >=3: score+=1
                if fat >=3: score+=1
                if carbs >=30: score+=1

                health_statuts = {
                    4:"Excellent",
                    3:"Good",
                    2:"Fair",
                    1:"Poor",
                    0:"Very Poor"
                }

                # st.markdown(f"### Health Score: {score}/4 - **{health_statuts[score]}**")

                #Meal Suggestion
                st.markdown("### Suggested Pairing:")
                suggestions ={
                    "banana": "peanut butter",
                    "oats": "milk or yogurt",
                    "eggs": "whole grain bread"
                }
                default_suggestion = "banana"

                st.info(suggestions.get(food_item.lower(),default_suggestion))

            else:
                st.error("API error")

        except Exception as e:
            st.error(f"Error: {str(e)}")