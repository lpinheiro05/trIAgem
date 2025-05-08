import chromadb
from chromadb.utils import embedding_functions
from dotenv import load_dotenv
import os
import json

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


class TriageAgent:
    def __init__(self):
        self.client = chromadb.PersistentClient(path="chroma_db")
        self.embed_fn = embedding_functions.OpenAIEmbeddingFunction(
            api_key=OPENAI_API_KEY
        )
        self.collection = self.client.get_collection(
            name="protocol", embedding_function=self.embed_fn
        )

        # Initial questions to start the triage
        self.initial_questions = [
            "What is your main complaint or symptom?",
            "How long have you been experiencing this?",
            "Is this the first time you're experiencing this?",
            "Have you had any similar symptoms before?",
            "Are you taking any medications?",
            "Do you have any known allergies?",
            "Have you had any recent injuries or accidents?",
            "Are you experiencing any other symptoms along with your main complaint?",
        ]

        self.current_question_index = 0
        self.patient_responses = {}

    def get_next_question(self):
        """Get the next question in the triage process"""
        if self.current_question_index < len(self.initial_questions):
            question = self.initial_questions[self.current_question_index]
            self.current_question_index += 1
            return {"type": "question", "content": question}
        else:
            return self.analyze_responses()

    def process_response(self, response):
        """Process the patient's response to the current question"""
        question = self.initial_questions[self.current_question_index - 1]
        self.patient_responses[question] = response
        return self.get_next_question()

    def analyze_responses(self):
        """Analyze all responses and return relevant protocol information"""
        # Create a summary of the patient's condition
        condition_summary = " ".join(self.patient_responses.values())

        # Query the protocol for relevant information
        results = self.collection.query(query_texts=[condition_summary], n_results=3)

        # Format the response
        protocol_info = []
        for doc, metadata in zip(results["documents"][0], results["metadatas"][0]):
            protocol_info.append({"content": doc, "page": metadata["page"]})

        friendly_summary = self.generate_friendly_summary(
            protocol_info, condition_summary
        )

        return {
            "type": "analysis",
            "summary": condition_summary,
            "protocol_info": protocol_info,
            "risk_level": self.determine_risk_level(condition_summary, protocol_info),
            "friendly_summary": friendly_summary,
        }

    def determine_risk_level(self, summary, protocol_info):
        """Determine the risk level based on the protocol information"""
        # This is a simplified version - you might want to make this more sophisticated
        if any("vermelho" in info["content"].lower() for info in protocol_info):
            return "red"
        elif any("laranja" in info["content"].lower() for info in protocol_info):
            return "orange"
        elif any("amarelo" in info["content"].lower() for info in protocol_info):
            return "yellow"
        elif any("verde" in info["content"].lower() for info in protocol_info):
            return "green"
        elif any("azul" in info["content"].lower() for info in protocol_info):
            return "blue"
        return "unknown"

    def generate_friendly_summary(self, protocol_info, condition_summary):
        # Simple rule-based summary for demonstration
        if not protocol_info:
            return "No specific condition detected. Please consult a healthcare professional."
        text = " ".join([info["content"] for info in protocol_info]).lower()
        if "cabeça" in text or "dor de cabeça" in text:
            return "You may be experiencing a severe headache or neurological symptoms."
        if "trauma" in text or "acidente" in text:
            return "There are signs of trauma or injury. Please seek medical attention if you feel unwell."
        if "convuls" in text:
            return "There are indications of possible seizures. Immediate medical attention may be required."
        if "febre" in text or "temperatura" in text:
            return "Fever or abnormal temperature detected. Monitor your symptoms and seek care if needed."
        # Fallback
        return "Our system detected symptoms that may require medical attention. Please consult a healthcare professional."


# Example usage
if __name__ == "__main__":
    agent = TriageAgent()

    # Simulate a conversation
    while True:
        response = agent.get_next_question()
        if response["type"] == "question":
            print(f"\nAgent: {response['content']}")
            user_input = input("Patient: ")
            agent.process_response(user_input)
        else:
            print("\nAnalysis:")
            print(f"Summary: {response['summary']}")
            print("\nProtocol Information:")
            for info in response["protocol_info"]:
                print(f"\nPage {info['page']}:")
                print(info["content"])
            print(f"\nRisk Level: {response['risk_level']}")
            print(f"\nFriendly Summary: {response['friendly_summary']}")
            break
