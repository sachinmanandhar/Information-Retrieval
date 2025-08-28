import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from sklearn.pipeline import Pipeline
import re
import string
from collections import Counter
import matplotlib.pyplot as plt
import seaborn as sns

# NLTK imports for advanced text processing
try:
    import nltk
    from nltk.corpus import stopwords
    from nltk.tokenize import word_tokenize
    from nltk.stem import PorterStemmer
    from nltk.stem import WordNetLemmatizer
    
    # Download required NLTK data
    nltk.download('punkt', quiet=True)
    nltk.download('stopwords', quiet=True)
    nltk.download('wordnet', quiet=True)
    nltk.download('omw-1.4', quiet=True)
    
    NLTK_AVAILABLE = True
except ImportError:
    print("NLTK not available. Install with: pip install nltk")
    NLTK_AVAILABLE = False

class DocumentClassifier:
    def __init__(self, use_nltk=True, remove_stopwords=True, use_stemming=False, use_lemmatization=True):
        """Initialize the document classifier with sample documents."""
        self.documents = self._create_sample_documents()
        self.model = None
        self.vectorizer = None
        self.pipeline = None
        self.use_nltk = use_nltk and NLTK_AVAILABLE
        self.remove_stopwords = remove_stopwords
        self.use_stemming = use_stemming
        self.use_lemmatization = use_lemmatization
        
        if self.use_nltk:
            self.stop_words = set(stopwords.words('english'))
            self.stemmer = PorterStemmer()
            self.lemmatizer = WordNetLemmatizer()
        else:
            self.stop_words = set()
            print("Warning: NLTK not available, using basic preprocessing only.")
        
    def _create_sample_documents(self):
        """Create a comprehensive dataset of documents for three categories."""
        
        # Politics documents (sample texts inspired by common political topics)
        politics_docs = [
            "The government announced new policies to address climate change and environmental protection.",
            "Election results show a significant shift in voter preferences across multiple constituencies.",
            "The parliament is debating the new healthcare reform bill proposed by the ruling party.",
            "Foreign ministry officials met to discuss international trade agreements and diplomatic relations.",
            "The president's approval ratings have declined following recent economic policy announcements.",
            "Opposition parties criticized the government's handling of the immigration crisis.",
            "New legislation aims to increase transparency in political campaign financing.",
            "The Supreme Court ruling on constitutional matters has sparked political debate.",
            "Local elections demonstrate changing political dynamics in rural and urban areas.",
            "International sanctions were imposed following violations of human rights agreements.",
            "The defense minister outlined new military spending priorities in parliament today.",
            "Political analysts predict coalition governments will become more common after recent elections.",
            "Voting rights activists are pushing for electoral reform and improved ballot access.",
            "The ambassador's comments on foreign policy have created diplomatic tensions.",
            "Congressional hearings on government oversight have revealed significant policy failures.",
            "Political parties are forming alliances ahead of the upcoming general election.",
            "The mayor's anti-corruption campaign has gained support from civic organizations.",
            "International leaders gathered for the climate summit to discuss environmental policies.",
            "The governor signed executive orders addressing state budget priorities and public spending.",
            "Political protests have emerged in response to proposed changes in civil liberties.",
            "Senate committees are reviewing proposed amendments to tax policy legislation.",
            "The judicial appointment process has become a contentious political issue.",
            "Foreign aid distribution policies are under scrutiny by international monitoring groups.",
            "Local government reforms aim to improve public services and administrative efficiency.",
            "The constitutional convention will address fundamental questions about democratic governance.",
            "Political scandals have dominated news coverage and affected public trust in institutions.",
            "International diplomatic negotiations continue regarding trade disputes and tariff policies.",
            "The legislative session concluded with passage of several key infrastructure bills.",
            "Political campaign strategies are evolving with new digital communication technologies.",
            "Government transparency initiatives aim to increase public access to policy information.",
            "Electoral district boundaries are being redrawn following the latest census data.",
            "The foreign policy establishment is divided on approaches to international conflicts.",
            "Political parties are developing platforms addressing economic inequality and social justice.",
            "The state legislature passed bipartisan legislation on education funding and reform.",
            "Government agencies are implementing new cybersecurity measures to protect sensitive data.",
        ]
        
        # Business documents
        business_docs = [
            "The company reported record quarterly profits due to strong consumer demand and operational efficiency.",
            "Stock markets reached new highs as investors responded positively to economic indicators.",
            "The merger between two major corporations will create significant synergies and market opportunities.",
            "Startup companies are attracting venture capital investment in artificial intelligence and technology sectors.",
            "Global supply chain disruptions continue to affect manufacturing costs and delivery schedules.",
            "The Federal Reserve's interest rate decisions impact corporate borrowing and investment strategies.",
            "E-commerce platforms experienced unprecedented growth during the digital transformation period.",
            "Corporate earnings reports exceeded analyst expectations across multiple industry sectors.",
            "Small businesses are adapting to new market conditions through innovative service offerings.",
            "The initial public offering attracted significant investor interest and raised substantial capital.",
            "Cryptocurrency markets have shown extreme volatility affecting institutional and retail investors.",
            "Manufacturing productivity increased through automation and advanced production technologies.",
            "Consumer spending patterns have shifted toward sustainable and environmentally friendly products.",
            "The acquisition deal will expand the company's market presence in emerging economies.",
            "Labor shortages in key industries are driving wage increases and recruitment challenges.",
            "Financial technology companies are revolutionizing traditional banking and payment systems.",
            "Real estate markets continue to show strong performance in metropolitan areas.",
            "International trade agreements are creating new opportunities for export-oriented businesses.",
            "The board of directors approved a strategic plan focusing on digital transformation initiatives.",
            "Market research indicates changing consumer preferences toward subscription-based services.",
            "Corporate social responsibility programs are becoming essential for brand reputation management.",
            "The economic recovery has led to increased business investment in research and development.",
            "Supply chain resilience strategies are being implemented to mitigate future disruption risks.",
            "Artificial intelligence applications are improving business process automation and efficiency.",
            "The company's sustainability initiatives have reduced operational costs and environmental impact.",
            "Private equity firms are increasing investments in healthcare and biotechnology sectors.",
            "Remote work policies have transformed corporate real estate needs and office space utilization.",
            "Customer retention strategies focus on personalized experiences and loyalty program development.",
            "The quarterly earnings call highlighted strong performance in international markets.",
            "Business leaders are addressing workforce diversity and inclusion through comprehensive programs.",
            "Innovation labs are developing cutting-edge products to maintain competitive advantages.",
            "The partnership agreement will leverage complementary strengths and shared resources.",
            "Market analysts recommend diversified investment portfolios to manage economic uncertainty.",
            "Corporate governance practices are evolving to meet increased regulatory requirements.",
            "The expansion strategy includes opening new facilities in high-growth market segments.",
        ]
        
        # Health documents
        health_docs = [
            "Medical researchers have discovered a promising new treatment for autoimmune diseases.",
            "The vaccination campaign has significantly reduced infection rates in the target population.",
            "Clinical trials demonstrate the effectiveness of personalized medicine approaches for cancer treatment.",
            "Public health officials are monitoring disease outbreaks and implementing prevention measures.",
            "Mental health awareness programs are expanding access to counseling and therapeutic services.",
            "The new medical device received regulatory approval after extensive safety and efficacy testing.",
            "Healthcare providers are adopting telemedicine technologies to improve patient access and care.",
            "Nutrition studies reveal the importance of dietary fiber for digestive health and disease prevention.",
            "The hospital implemented new infection control protocols to protect patients and healthcare workers.",
            "Pharmaceutical companies are developing innovative treatments for rare genetic disorders.",
            "Exercise and physical activity programs show significant benefits for cardiovascular health outcomes.",
            "The medical conference featured presentations on breakthrough treatments and diagnostic techniques.",
            "Health insurance reforms aim to improve coverage and reduce costs for essential medical services.",
            "Preventive care initiatives focus on early detection and intervention for chronic diseases.",
            "The research study examined the relationship between sleep quality and immune system function.",
            "Healthcare technology innovations are improving surgical precision and patient recovery times.",
            "Public health campaigns promote vaccination and disease prevention in vulnerable communities.",
            "The medical school curriculum incorporates new training methods and evidence-based practices.",
            "Genetic testing advances are enabling more accurate diagnosis and treatment of inherited conditions.",
            "Healthcare quality metrics demonstrate improvements in patient safety and treatment outcomes.",
            "The clinical practice guidelines were updated based on the latest scientific evidence.",
            "Medical professionals are addressing healthcare disparities through community outreach programs.",
            "The pharmaceutical research pipeline includes several promising treatments for neurological disorders.",
            "Hospital administration is implementing electronic health records to improve care coordination.",
            "The health screening program detected early-stage diseases in high-risk patient populations.",
            "Medical education programs are training healthcare workers for emerging public health challenges.",
            "The therapeutic intervention showed remarkable success in treating previously incurable conditions.",
            "Healthcare policy reforms focus on improving access to mental health and substance abuse treatment.",
            "The medical device company announced breakthrough innovations in minimally invasive surgical techniques.",
            "Public health surveillance systems are monitoring population health trends and disease patterns.",
            "The rehabilitation program helps patients recover function and independence after serious injuries.",
            "Medical research collaborations are accelerating the development of new diagnostic tools.",
            "Healthcare delivery models are evolving to provide more patient-centered and coordinated care.",
            "The wellness program promotes healthy lifestyle choices and preventive health behaviors.",
            "Clinical decision support systems are helping healthcare providers make more informed treatment decisions.",
        ]
        
        # Create labeled dataset
        documents = []
        
        for doc in politics_docs:
            documents.append({'text': doc, 'category': 'Politics'})
            
        for doc in business_docs:
            documents.append({'text': doc, 'category': 'Business'})
            
        for doc in health_docs:
            documents.append({'text': doc, 'category': 'Health'})
            
        return pd.DataFrame(documents)
    
    def preprocess_text(self, text, remove_stopwords=None):
        """Clean and preprocess text data with optional NLTK features."""
        if remove_stopwords is None:
            remove_stopwords = self.remove_stopwords
            
        # Convert to lowercase
        text = text.lower()
        
        if self.use_nltk:
            # Tokenize using NLTK
            tokens = word_tokenize(text)
            
            # Remove punctuation and non-alphabetic tokens
            tokens = [token for token in tokens if token.isalpha()]
            
            # Remove stop words if requested
            if remove_stopwords:
                tokens = [token for token in tokens if token not in self.stop_words]
            
            # Apply stemming if requested
            if self.use_stemming:
                tokens = [self.stemmer.stem(token) for token in tokens]
            
            # Apply lemmatization if requested
            if self.use_lemmatization:
                tokens = [self.lemmatizer.lemmatize(token) for token in tokens]
            
            # Join tokens back to string
            text = ' '.join(tokens)
        else:
            # Basic preprocessing without NLTK
            # Remove punctuation
            text = text.translate(str.maketrans('', '', string.punctuation))
            # Remove extra whitespace
            text = ' '.join(text.split())
        
        return text
    
    def train_model(self, test_size=0.2, random_state=42, compare_preprocessing=True):
        """Train the Naive Bayes classifier with optional preprocessing comparison."""
        print("Training Document Classification Model...")
        print(f"Total documents: {len(self.documents)}")
        print(f"Category distribution:")
        print(self.documents['category'].value_counts())
        print(f"NLTK preprocessing: {'Enabled' if self.use_nltk else 'Disabled'}")
        print(f"Stop word removal: {'Enabled' if self.remove_stopwords else 'Disabled'}")
        print()
        
        # Split the data
        X = self.documents['text']
        y = self.documents['category']
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )
        
        # Store for comparison
        self.X_test, self.y_test = X_test, y_test
        
        # Create pipeline with TF-IDF vectorizer and Naive Bayes classifier
        vectorizer_params = {
            'max_features': 5000,
            'ngram_range': (1, 2),
            'min_df': 1,
            'max_df': 0.95
        }
        
        # Use NLTK stop words if available, otherwise sklearn's
        if self.use_nltk and self.remove_stopwords:
            vectorizer_params['stop_words'] = list(self.stop_words)
        elif not self.use_nltk:
            vectorizer_params['stop_words'] = 'english'
            
        self.pipeline = Pipeline([
            ('tfidf', TfidfVectorizer(**vectorizer_params)),
            ('classifier', MultinomialNB(alpha=1.0))
        ])
        
        # Train the model
        self.pipeline.fit(X_train, y_train)
        
        # Make predictions
        y_pred = self.pipeline.predict(X_test)
        
        # Calculate accuracy
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"Model Training Complete!")
        print(f"Accuracy: {accuracy:.4f}")
        print("\nClassification Report:")
        print(classification_report(y_test, y_pred))
        
        # Display confusion matrix
        cm = confusion_matrix(y_test, y_pred)
        plt.figure(figsize=(8, 6))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                    xticklabels=self.pipeline.classes_, 
                    yticklabels=self.pipeline.classes_)
        plt.title('Confusion Matrix')
        plt.xlabel('Predicted')
        plt.ylabel('Actual')
        plt.show()
        
        # Compare preprocessing methods if requested
        if compare_preprocessing and self.use_nltk:
            self._compare_preprocessing_methods()
        
        return accuracy
    
    def _compare_preprocessing_methods(self):
        """Compare different preprocessing approaches."""
        print("\n" + "="*60)
        print("PREPROCESSING COMPARISON")
        print("="*60)
        
        test_cases = [
            "The government and opposition parties are debating healthcare policies",
            "Stock market investors are analyzing quarterly earnings reports",
            "Medical researchers have discovered new treatments for diseases"
        ]
        
        for i, text in enumerate(test_cases, 1):
            print(f"\nTest Case {i}: '{text}'")
            print("-" * 50)
            
            # Original text
            print(f"Original: {text}")
            
            # With stop words
            processed_with_stops = self.preprocess_text(text, remove_stopwords=False)
            print(f"With stop words: {processed_with_stops}")
            
            # Without stop words  
            processed_without_stops = self.preprocess_text(text, remove_stopwords=True)
            print(f"Without stop words: {processed_without_stops}")
            
            # Show removed stop words
            original_tokens = set(word_tokenize(text.lower()))
            processed_tokens = set(processed_without_stops.split())
            removed_words = original_tokens - processed_tokens - set(string.punctuation)
            if removed_words:
                print(f"Removed stop words: {', '.join(sorted(removed_words))}")
    
    def test_stopword_impact(self):
        """Test the impact of stop word removal on classification."""
        if self.pipeline is None:
            raise ValueError("Model has not been trained yet. Call train_model() first.")
        
        print("\n" + "="*60)
        print("STOP WORD REMOVAL IMPACT ANALYSIS")
        print("="*60)
        
        test_cases = [
            ("The government and the opposition are debating", "Politics"),
            ("The company and investors are analyzing profits", "Business"), 
            ("The doctors and patients are discussing treatment", "Health"),
            ("government opposition debating", "Politics (no stops)"),
            ("company investors analyzing profits", "Business (no stops)"),
            ("doctors patients discussing treatment", "Health (no stops)")
        ]
        
        for text, description in test_cases:
            result = self.classify_document(text)
            print(f"\nText: '{text}' ({description})")
            print(f"Predicted: {result['prediction']} (confidence: {result['confidence']:.3f})")
            
            # Show top 2 predictions
            sorted_probs = sorted(result['probabilities'].items(), 
                                key=lambda x: x[1], reverse=True)
            for category, prob in sorted_probs:
                print(f"  {category}: {prob:.3f}")
    
    def demonstrate_nltk_features(self):
        """Demonstrate NLTK preprocessing features."""
        if not self.use_nltk:
            print("NLTK features not available.")
            return
            
        print("\n" + "="*60)
        print("NLTK PREPROCESSING DEMONSTRATION")
        print("="*60)
        
        sample_texts = [
            "The governments are running successful healthcare programs",
            "Companies were analyzing their financial performances",
            "Doctors have been treating patients with new medicines"
        ]
        
        for text in sample_texts:
            print(f"\nOriginal: '{text}'")
            print("-" * 40)
            
            # Tokenization
            tokens = word_tokenize(text.lower())
            print(f"Tokens: {tokens}")
            
            # Remove stop words
            filtered_tokens = [w for w in tokens if w not in self.stop_words and w.isalpha()]
            print(f"Without stop words: {filtered_tokens}")
            
            # Stemming
            if self.use_stemming:
                stemmed = [self.stemmer.stem(w) for w in filtered_tokens]
                print(f"Stemmed: {stemmed}")
            
            # Lemmatization  
            if self.use_lemmatization:
                lemmatized = [self.lemmatizer.lemmatize(w) for w in filtered_tokens]
                print(f"Lemmatized: {lemmatized}")
    
    def classify_document(self, text):
        """Classify a new document."""
        if self.pipeline is None:
            raise ValueError("Model has not been trained yet. Call train_model() first.")
        
        # Get prediction and probability
        prediction = self.pipeline.predict([text])[0]
        probabilities = self.pipeline.predict_proba([text])[0]
        
        # Get class probabilities
        classes = self.pipeline.classes_
        prob_dict = dict(zip(classes, probabilities))
        
        return {
            'prediction': prediction,
            'confidence': max(probabilities),
            'probabilities': prob_dict
        }
    
    def analyze_features(self, top_n=10):
        """Analyze most important features for each class."""
        if self.pipeline is None:
            raise ValueError("Model has not been trained yet. Call train_model() first.")
        
        # Get feature names and coefficients
        vectorizer = self.pipeline.named_steps['tfidf']
        classifier = self.pipeline.named_steps['classifier']
        
        feature_names = vectorizer.get_feature_names_out()
        
        print("Top Features for Each Category:")
        print("=" * 50)
        
        for i, category in enumerate(classifier.classes_):
            # Get feature log probabilities for this class
            log_probs = classifier.feature_log_prob_[i]
            
            # Get top features
            top_indices = np.argsort(log_probs)[-top_n:][::-1]
            top_features = [feature_names[idx] for idx in top_indices]
            top_probs = [log_probs[idx] for idx in top_indices]
            
            print(f"\n{category}:")
            for feature, prob in zip(top_features, top_probs):
                print(f"  {feature}: {prob:.4f}")
    
    def test_various_inputs(self):
        """Test the classifier with various types of inputs."""
        if self.pipeline is None:
            raise ValueError("Model has not been trained yet. Call train_model() first.")
        
        # Test cases with different characteristics
        test_cases = [
            # Short inputs
            ("Election results", "Politics (short)"),
            ("Stock prices", "Business (short)"),
            ("Medical treatment", "Health (short)"),
            
            # Long inputs
            ("The comprehensive healthcare reform bill includes provisions for universal coverage, "
             "preventive care programs, mental health services, and prescription drug pricing "
             "regulations to improve patient outcomes and reduce healthcare costs.", "Health (long)"),
            
            ("The company's strategic acquisition of the technology startup will enable expansion "
             "into artificial intelligence markets, create operational synergies, and provide "
             "competitive advantages in the rapidly evolving digital transformation landscape.", "Business (long)"),
            
            # With stop words
            ("The government and the opposition parties are debating about the new policies", "Politics (with stop words)"),
            
            # Without stop words (manually removed)
            ("government opposition debate policies", "Politics (without stop words)"),
            
            # Heavy stop word content
            ("The and a of in on at by for with", "Only stop words"),
            
            # Mixed/ambiguous
            ("The health minister announced new budget allocations for public hospitals", "Mixed (health + politics)"),
            
            # Edge cases
            ("profits healthcare technology", "Mixed keywords"),
            ("", "Empty string"),
            ("The quick brown fox jumps over the lazy dog", "Irrelevant content"),
        ]
        
        print("\nTesting Various Input Types:")
        print("=" * 60)
        
        for text, description in test_cases:
            if text:  # Skip empty strings for display
                result = self.classify_document(text)
                print(f"\nInput ({description}): '{text}'")
                print(f"Predicted: {result['prediction']} (confidence: {result['confidence']:.3f})")
                print("Probabilities:")
                for category, prob in result['probabilities'].items():
                    print(f"  {category}: {prob:.3f}")
                    
                # Show preprocessing if NLTK is used
                if self.use_nltk and len(text.split()) > 1:
                    preprocessed = self.preprocess_text(text)
                    if preprocessed != text.lower().translate(str.maketrans('', '', string.punctuation)):
                        print(f"Preprocessed: '{preprocessed}'")
            else:
                print(f"\nInput ({description}): [Empty string]")
                print("Note: Empty strings cannot be classified reliably.")
        
        # Test stop word impact
        self.test_stopword_impact()
        
        # Demonstrate NLTK features
        self.demonstrate_nltk_features()

def main():
    """Main function to demonstrate the document classification system."""
    
    print("Document Classification System with NLTK")
    print("=" * 50)
    print("This system classifies documents into three categories:")
    print("1. Politics")
    print("2. Business") 
    print("3. Health")
    print()
    
    # Create classifier with NLTK features
    print("Initializing classifier with NLTK preprocessing...")
    classifier = DocumentClassifier(
        use_nltk=True, 
        remove_stopwords=True, 
        use_stemming=False, 
        use_lemmatization=True
    )
    
    # Train the model
    accuracy = classifier.train_model(compare_preprocessing=True)
    
    # Analyze important features
    classifier.analyze_features()
    
    # Test various input types (now includes NLTK demonstrations)
    classifier.test_various_inputs()
    
    # Compare different configurations
    print("\n" + "="*60)
    print("COMPARING DIFFERENT NLTK CONFIGURATIONS")
    print("="*60)
    
    configurations = [
        {"name": "With Stop Words + Lemmatization", "remove_stopwords": False, "use_lemmatization": True},
        {"name": "Without Stop Words + Lemmatization", "remove_stopwords": True, "use_lemmatization": True},
        {"name": "Without Stop Words + Stemming", "remove_stopwords": True, "use_stemming": True, "use_lemmatization": False},
    ]
    
    test_text = "The government officials are discussing new healthcare policies and business regulations"
    
    for config in configurations:
        print(f"\n{config['name']}:")
        temp_classifier = DocumentClassifier(**config)
        temp_classifier.train_model(compare_preprocessing=False)
        result = temp_classifier.classify_document(test_text)
        print(f"  Text: '{test_text}'")
        print(f"  Predicted: {result['prediction']} (confidence: {result['confidence']:.3f})")
    
    # Interactive classification
    print("\n" + "=" * 60)
    print("Interactive Document Classification")
    print("Enter documents to classify (or 'quit' to exit):")
    print("=" * 60)
    
    while True:
        user_input = input("\nEnter document text: ").strip()
        
        if user_input.lower() in ['quit', 'exit', 'q']:
            break
        
        if not user_input:
            print("Please enter some text to classify.")
            continue
        
        try:
            result = classifier.classify_document(user_input)
            print(f"\nClassification Result:")
            print(f"Predicted Category: {result['prediction']}")
            print(f"Confidence: {result['confidence']:.3f}")
            
            # Show preprocessing
            if classifier.use_nltk:
                preprocessed = classifier.preprocess_text(user_input)
                print(f"Preprocessed text: '{preprocessed}'")
            
            print("\nAll Probabilities:")
            for category, prob in sorted(result['probabilities'].items(), 
                                       key=lambda x: x[1], reverse=True):
                print(f"  {category}: {prob:.3f}")
        
        except Exception as e:
            print(f"Error classifying document: {e}")
    
    print("\nThank you for using the Document Classification System!")

if __name__ == "__main__":
    # Installation instructions
    print("Required packages:")
    print("pip install pandas numpy scikit-learn matplotlib seaborn nltk")
    print("\nStarting system...")
    print("-" * 50)
    main()