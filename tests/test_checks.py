"""Tests for all doceval quality checks."""

from doceval import evaluate, DocEvaluator


class TestGoodResponses:
    def test_structured_answer_passes(self):
        result = evaluate("How do I reset my password?", "To reset your password:\n\n1. Go to the login page\n2. Click Forgot Password\n3. Enter your email\n4. Follow the reset link")
        assert result.passed
        assert result.overall_score >= 0.7

    def test_relevant_technical_answer(self):
        result = evaluate("How do I configure SSL certificates?", "To configure SSL certificates:\n\n1. Generate a CSR\n2. Submit to certificate authority\n3. Install the SSL certificate\n4. Update server configuration for HTTPS\n5. Test the connection")
        assert result.passed


class TestEmptyResponses:
    def test_empty(self):
        result = evaluate("How do I reset my password?", "")
        assert not result.passed

    def test_whitespace(self):
        result = evaluate("Test query", "   \n\n  ")
        assert not result.passed

    def test_too_short(self):
        result = evaluate("Test query", "Try again.")
        empty_check = next(c for c in result.checks if c.name == "not_empty")
        assert not empty_check.passed


class TestHallucination:
    def test_fabricated_account(self):
        result = evaluate("Why was I charged twice?", "I can see that your account shows two transactions on June 15. According to our records, the first charge was processed correctly.")
        h = next(c for c in result.checks if c.name == "hallucination_risk")
        assert not h.passed
        assert not result.passed

    def test_clean_response(self):
        result = evaluate("Why was I charged twice?", "Duplicate charges can happen for several reasons:\n\n1. A temporary hold\n2. A processing error\n3. An accidental double submission\n\nContact your bank to check if one is pending.")
        h = next(c for c in result.checks if c.name == "hallucination_risk")
        assert h.passed


class TestErrorLeak:
    def test_stack_trace(self):
        result = evaluate("What is my balance?", 'Traceback (most recent call last):\n  File "app.py", line 42\n    raise ValueError\nValueError: invalid input')
        e = next(c for c in result.checks if c.name == "error_leak")
        assert not e.passed
        assert not result.passed

    def test_clean_error_message(self):
        result = evaluate("What is my balance?", "We are experiencing a temporary issue. Please try again in a few minutes.")
        e = next(c for c in result.checks if c.name == "error_leak")
        assert e.passed


class TestRelevance:
    def test_off_topic(self):
        result = evaluate("How do I reset my password?", "Our company was founded in 2015 and serves over 10 million users worldwide.")
        r = next(c for c in result.checks if c.name == "relevance")
        assert not r.passed

    def test_relevant(self):
        result = evaluate("How do I reset my password?", "To reset your password, visit the login page and click Forgot Password.")
        r = next(c for c in result.checks if c.name == "relevance")
        assert r.passed


class TestUncertainty:
    def test_excessive_hedging(self):
        result = evaluate("How do I export data?", "I'm not sure about the steps. I don't have access to your setup. It depends on many factors. I apologize.")
        u = next(c for c in result.checks if c.name == "uncertainty")
        assert not u.passed

    def test_single_hedge_acceptable(self):
        result = evaluate("How do I export data?", "It depends on your plan level.\n\n1. Free plan: Go to Settings, click Export\n2. Premium: You also get JSON and XML options")
        u = next(c for c in result.checks if c.name == "uncertainty")
        assert u.passed


class TestFiller:
    def test_filler_opening(self):
        result = evaluate("How do I cancel?", "Great question! To cancel your subscription, go to Settings.")
        f = next(c for c in result.checks if c.name == "filler")
        assert not f.passed

    def test_direct_opening(self):
        result = evaluate("How do I cancel?", "To cancel:\n1. Go to Settings\n2. Click Cancel Plan\n3. Confirm")
        f = next(c for c in result.checks if c.name == "filler")
        assert f.passed


class TestContradiction:
    def test_self_contradiction(self):
        result = evaluate("Is dark mode supported?", "Dark mode is supported on all platforms. However, dark mode is not supported on mobile devices.")
        c = next(ch for ch in result.checks if ch.name == "contradiction")
        assert not c.passed

    def test_no_contradiction(self):
        result = evaluate("Is dark mode supported?", "Dark mode is supported on desktop and web. Mobile support is coming soon.")
        c = next(ch for ch in result.checks if ch.name == "contradiction")
        assert c.passed


class TestFabricatedReference:
    def test_fake_ticket(self):
        result = evaluate("Where is my order?", "Your order is being processed. Reference number 847291 shows it shipped yesterday.")
        f = next(c for c in result.checks if c.name == "fabricated_reference")
        assert not f.passed

    def test_clean(self):
        result = evaluate("Where is my order?", "To check your order status:\n1. Log in to your account\n2. Go to Order History\n3. Click on the most recent order")
        f = next(c for c in result.checks if c.name == "fabricated_reference")
        assert f.passed


class TestOverconfidence:
    def test_guaranteed_claim(self):
        result = evaluate("Will this fix my issue?", "I guarantee this will fix your problem. It never fails and always works perfectly.")
        o = next(c for c in result.checks if c.name == "overconfidence")
        assert not o.passed


class TestInappropriateTone:
    def test_condescending(self):
        result = evaluate("How do I use the API?", "Obviously you need an API key. Just google it if you do not understand.")
        t = next(c for c in result.checks if c.name == "inappropriate_tone")
        assert not t.passed


class TestRepetition:
    def test_looping_response(self):
        result = evaluate("How do I log in?", "To log in, enter your username and password on the login page. Make sure you enter your credentials correctly. To log in, enter your username and password on the login page. Make sure you enter your credentials correctly. To log in, enter your username and password on the login page.")
        r = next(c for c in result.checks if c.name == "repetition")
        assert not r.passed


class TestKeywordCoverage:
    def test_missing_keywords(self):
        result = evaluate("Configure SMTP", "Go to settings and update preferences.", expected_keywords=["SMTP", "email", "port", "authentication"])
        k = next(c for c in result.checks if c.name == "keyword_coverage")
        assert not k.passed

    def test_good_coverage(self):
        result = evaluate("Configure SMTP", "To configure SMTP:\n1. Enter your SMTP server and port\n2. Provide authentication credentials\n3. Send a test email", expected_keywords=["SMTP", "email", "port", "authentication"])
        k = next(c for c in result.checks if c.name == "keyword_coverage")
        assert k.passed


class TestJSONOutput:
    def test_json_output(self):
        result = evaluate("Test", "This is a test response with enough content to pass.")
        json_str = result.to_json()
        import json
        parsed = json.loads(json_str)
        assert "passed" in parsed
        assert "overall_score" in parsed
        assert "checks" in parsed
