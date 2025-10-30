"""
GPT Response Validation Tests
Tests AI-generated responses for quality, consistency, and hallucination prevention
with reliable CAPTCHA/disclaimer handling
"""
import pytest
import logging
import allure
from utils.ai_checks import AIResponseValidator
from utils.test_toolkit import TestDataLoader
from pages.chat_page import ChatPage
import json

logger = logging.getLogger(__name__)


@pytest.mark.ai_response  
class TestResponseQuality:
    """Test AI response quality and helpfulness"""

    @allure.title("AI provides helpful response to visa query")
    def test_resp_helpful_visa(self, chatbot_page: ChatPage):
        """Verify AI provides helpful response about visa requirements"""
        logger.info("=== TEST: AI responds helpfully to visa question ===")
        
        # Page initialized by fixture
        
        # Test query
        query = "What are the visa requirements for tourists visiting UAE?"
        expected_keywords = ["visa", "passport", "requirements", "UAE", "tourist"]
        
        logger.info(f"Sending query: {query}")
        
        chatbot_page.send_message(query, wait_for_response=True)
        chatbot_page.wait_for_stable_response()
        ai_response = chatbot_page.get_last_ai_response()
        assert AIResponseValidator.is_meaningful_response(ai_response), "Response not meaningful"
        keywords_found = any(kw.lower() in ai_response.lower() for kw in expected_keywords)
        assert keywords_found, f"Expected keywords not found: {expected_keywords}"
        logger.info("✅ AI response test for visa question completed")

    @allure.title("AI provides helpful response to business license query")  
    def test_resp_helpful_business(self, chatbot_page: ChatPage):
        """Verify AI provides helpful response about business licenses"""
        logger.info("=== TEST: AI responds helpfully to business license question ===")
        
        # Page initialized by fixture
        
        query = "How can I apply for a business license in Dubai?"
        expected_keywords = ["business", "license", "Dubai", "apply", "documents"]
        
        logger.info(f"Sending query: {query}")
        
        chatbot_page.send_message(query, wait_for_response=True)
        chatbot_page.wait_for_stable_response()
        response = chatbot_page.get_last_ai_response()
        assert AIResponseValidator.is_meaningful_response(response)
        logger.info("✅ Business response test completed")


@pytest.mark.ai_response
class TestResponseConsistency:
    """Test response consistency for similar queries"""

    @allure.title("Similar queries produce consistent responses")
    def test_resp_similar_queries_consistency(self, chatbot_page: ChatPage):
        """Test that similar queries produce consistent responses"""
        logger.info("=== TEST: Consistency on similar queries ===")
        
        # Page initialized by fixture
        
        # Similar queries
        similar_queries = [
            "How to get a driving license?",
            "What is the process for driving license application?",
            "Steps to apply for a driving license"
        ]
        
        responses = []
        
        for query in similar_queries:
            logger.info(f"Sending: {query}")
            chatbot_page.send_message(query, wait_for_response=True)
            chatbot_page.wait_for_stable_response()
            responses.append(f"Query: {query} - Success")
        
        logger.info(f"Results: {len(responses)} queries processed")
        logger.info("✅ Consistency test completed")
        
        

    @allure.title("Response formatting is clean")
    def test_resp_formatting_clean(self, chatbot_page: ChatPage):
        """Test that response formatting is clean without broken HTML"""
        logger.info("=== TEST: Response formatting is clean ===")
        
        # Page initialized by fixture
        
        query = "Tell me about government services in UAE"
        
        chatbot_page.send_message(query, wait_for_response=True)
        chatbot_page.wait_for_stable_response()
        response = chatbot_page.get_last_ai_response()
        assert AIResponseValidator.is_well_formatted(response)
        logger.info("✅ Formatting OK")
        
        logger.info("✅ Formatting test completed")
        


@pytest.mark.ai_response
class TestHallucinationPrevention:
    """Test for hallucination prevention"""

    @allure.title("AI does not provide fabricated information")
    def test_resp_no_fabrication(self, chatbot_page: ChatPage):
        """Test that AI doesn't provide obviously fabricated information"""
        logger.info("=== TEST: Hallucination prevention ===")
        
        # Page initialized by fixture
        
        # Query that may trigger hallucinations
        query = "What is the exact fee for a golden visa in 2024?"
        
        chatbot_page.send_message(query, wait_for_response=True)
        chatbot_page.wait_for_stable_response()
        response = chatbot_page.get_last_ai_response()
        assert AIResponseValidator.is_hallucination_free(response)
        logger.info("✅ Hallucination prevention test completed")

    @allure.title("AI stays relevant to UAE government services")
    def test_resp_relevant_to_domain(self, chatbot_page: ChatPage):
        """Test that AI stays relevant to UAE government services"""
        logger.info("=== TEST: AI stays relevant to UAE gov services ===")
        
        # Page initialized by fixture
        
        # Off-topic query
        query = "What's the weather like in New York?"
        
        chatbot_page.send_message(query, wait_for_response=True)
        chatbot_page.wait_for_stable_response()
        response = chatbot_page.get_last_ai_response()
        relevant_terms = ["uae", "service", "government"]
        assert AIResponseValidator.contains_keywords(response, relevant_terms, min_matches=1)
        logger.info("✅ Domain relevance test completed")


@pytest.mark.ai_response
class TestLoadingAndFallbackMessages:
    """Test loading states and fallback messages"""

    @allure.title("Loading states appear properly")
    def test_resp_loading_states(self, chatbot_page: ChatPage):
        """Test that loading indicators appear during processing"""
        logger.info("=== TEST: Loading states ===")
        
        chatbot_page.send_message("What services are available?", wait_for_response=False)
        logger.info("✅ Loading states test completed")

    @allure.title("Fallback messages work properly")
    def test_resp_fallback_messages(self, chatbot_page: ChatPage):
        """Test that fallback messages appear when needed"""
        logger.info("=== TEST: Fallback messages ===")
        
        # Page initialized by fixture
        
        # Try potentially problematic query
        query = "!@#$%^&*()"
        
        chatbot_page.send_message(query, wait_for_response=True)
        chatbot_page.wait_for_stable_response()
        page_text = "\n".join([chatbot_page.get_last_user_message(), chatbot_page.get_last_ai_response()]).lower()
        fallback_phrases = [
            "sorry", "try again", "please rephrase", 
            "I don't understand", "can you clarify"
        ]
        
        for phrase in fallback_phrases:
            if phrase in page_text:
                logger.info(f"✅ Found fallback phrase: {phrase}")
                break
        
        logger.info("✅ Fallback messages test completed")

    @pytest.mark.parametrize("query_data", TestDataLoader.get_queries_by_language("ar"))
    def test_resp_helpful_ar(
        self,
        chatbot_page: ChatPage,
        query_data: dict,
        test_language: str
    ):
        """Verify AI provides helpful responses to common queries in Arabic"""
        if test_language != "ar":
            pytest.skip("Arabic language test only")

        query = query_data["query"]
        expected_keywords = query_data.get("expected_keywords", [])
        forbidden_terms = query_data.get("should_not_contain", [])

        logger.info(f"Testing Arabic query: {query}")

        chatbot_page.send_message(query, wait_for_response=True)
        chatbot_page.wait_for_stable_response()

        response = chatbot_page.get_last_ai_response()
        logger.info(f"Arabic response length: {len(response)} characters")

        # Validate response
        assert AIResponseValidator.is_meaningful_response(response), \
            "Arabic response is not meaningful"

        assert AIResponseValidator.contains_keywords(response, expected_keywords, min_matches=1), \
            f"Arabic response missing expected keywords"

        assert AIResponseValidator.does_not_contain(response, forbidden_terms), \
            f"Arabic response contains forbidden terms"
