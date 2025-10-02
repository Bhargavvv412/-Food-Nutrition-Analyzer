import os
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from loguru import logger
from llama_index.core import VectorStoreIndex,SimpleDirectoryReader,Settings


#load env
load_dotenv()
GEMINI_API = os.getenv("GEMINI_API")


logger.add("logs/app.log",rotation="10 MB")

llm = ChatGoogleGenerativeAI(
    model = "gemini-2.5-flash",
    api_key = GEMINI_API    
)

Settings.llm = llm

def build_food_index (data_path: str = "data") -> VectorStoreIndex:
    try:
        documents = SimpleDirectoryReader(data_path).load_data()
        index = VectorStoreIndex.from_documents(documents)
        logger.info("Food Knowledge index build done")
        return index
    
    except Exception as e:
        logger.error(f"Error while building food index: {e}")
        return None
    
#Ask qurtion from the index

def query_nutrition_knowledge(question: str)-> str:
    try:
        index = build_food_index()
        if not index:
            return "Unable to build index"
        
        query_engine = index.as_query_engine()
        response = query_engine.query(question)
        logger.info(f"Query executed: {question}")
        return str(response)
    except Exception as e:
        logger.error(f"Error during query: {str(e)}")
        return "Unable to answer the question at this momment"
    

def get_nutrition_info(food_item: str) -> str:
    try:
        response = llm.invoke(
            [
                {"role": "system", "content": "You are food nutrition expert"},
                {"role":"user","content":f"give me detailed nutrition info for: {food_item}"}
                ]
            )
        nutrition_data = response.content
        logger.info(f"Fetch nutrition data for {food_item}")
        return nutrition_data
    except Exception as e:
        logger.error(f"Gemini error: {str(e)}")
        return "Unable to fetch nutrition info"