# Document Classification API

This API provides endpoints for training a document classification model and classifying new documents into three categories: Politics, Business, and Health.

## Features

- **Model Training**: Train a Naive Bayes classifier with customizable preprocessing options
- **Document Classification**: Classify new documents with confidence scores and probabilities
- **NLTK Integration**: Advanced text preprocessing with stop word removal, stemming, and lemmatization
- **Model Status**: Check the current status of the trained model
- **Feature Analysis**: View the most important features for each category

## API Endpoints

### 1. Train Model

**POST** `/classify/train`

Trains the document classification model with specified parameters.

**Query Parameters:**

- `use_nltk` (bool, default: true): Use NLTK for advanced text processing
- `remove_stopwords` (bool, default: true): Remove stop words during preprocessing
- `use_stemming` (bool, default: false): Apply stemming to words
- `use_lemmatization` (bool, default: true): Apply lemmatization to words
- `test_size` (float, default: 0.2): Test set size for training (0.1 to 0.5)
- `random_state` (int, default: 42): Random seed for reproducibility

**Example:**

```bash
curl -X POST "http://localhost:8000/classify/train?use_nltk=true&remove_stopwords=true&use_lemmatization=true"
```

**Response:**

```json
{
  "accuracy": 0.9583,
  "message": "Model trained successfully!",
  "model_info": {
    "use_nltk": true,
    "remove_stopwords": true,
    "use_stemming": false,
    "use_lemmatization": true,
    "test_size": 0.2,
    "random_state": 42,
    "total_documents": 90,
    "categories": ["Politics", "Business", "Health"],
    "category_distribution": {
      "Politics": 30,
      "Business": 30,
      "Health": 30
    }
  }
}
```

### 2. Classify Document

**POST** `/classify/document`

Classifies a document using the trained model.

**Query Parameters:**

- `text` (string, required): Text document to classify
- `include_preprocessing` (bool, default: false): Include preprocessed text in response

**Example:**

```bash
curl -X POST "http://localhost:8000/classify/document?text=The government announced new climate policies&include_preprocessing=true"
```

**Response:**

```json
{
  "prediction": "Politics",
  "confidence": 0.9876,
  "probabilities": {
    "Politics": 0.9876,
    "Business": 0.0089,
    "Health": 0.0035
  },
  "preprocessed_text": "government announced new climate policies"
}
```

### 3. Check Model Status

**GET** `/classify/status`

Returns the current status of the document classifier.

**Example:**

```bash
curl "http://localhost:8000/classify/status"
```

**Response:**

```json
{
  "status": "trained",
  "message": "Model is ready for classification",
  "model_info": {
    "use_nltk": true,
    "remove_stopwords": true,
    "use_stemming": false,
    "use_lemmatization": true,
    "total_documents": 90,
    "categories": ["Politics", "Business", "Health"],
    "category_distribution": {
      "Politics": 30,
      "Business": 30,
      "Health": 30
    }
  }
}
```

### 4. Get Important Features

**GET** `/classify/features`

Returns the most important features for each category.

**Query Parameters:**

- `top_n` (int, default: 10): Number of top features to return (1 to 50)

**Example:**

```bash
curl "http://localhost:8000/classify/features?top_n=5"
```

**Response:**

```json
{
  "message": "Top 5 features for each category have been printed to console",
  "note": "Feature analysis is currently displayed in console output"
}
```

## Usage Examples

### Python Example

```python
import requests

# Train the model
response = requests.post("http://localhost:8000/classify/train", params={
    "use_nltk": True,
    "remove_stopwords": True,
    "use_lemmatization": True
})
print(f"Training accuracy: {response.json()['accuracy']}")

# Classify a document
response = requests.post("http://localhost:8000/classify/document", params={
    "text": "The company reported record profits this quarter",
    "include_preprocessing": True
})
result = response.json()
print(f"Predicted: {result['prediction']}")
print(f"Confidence: {result['confidence']:.3f}")
```

### JavaScript Example

```javascript
// Train the model
const trainResponse = await fetch(
  "/classify/train?use_nltk=true&remove_stopwords=true",
  {
    method: "POST",
  }
);
const trainResult = await trainResponse.json();
console.log(`Training accuracy: ${trainResult.accuracy}`);

// Classify a document
const classifyResponse = await fetch(
  "/classify/document?text=Medical breakthrough in cancer treatment&include_preprocessing=true",
  {
    method: "POST",
  }
);
const classifyResult = await classifyResponse.json();
console.log(`Predicted: ${classifyResult.prediction}`);
console.log(`Confidence: ${classifyResult.confidence}`);
```

## Error Handling

The API returns appropriate HTTP status codes and error messages:

- **400 Bad Request**: Invalid parameters or model not trained
- **500 Internal Server Error**: Training or classification failures

**Example Error Response:**

```json
{
  "detail": "Model not trained yet. Please call /classify/train first."
}
```

## Requirements

- Python 3.7+
- Required packages: `fastapi`, `uvicorn`, `pandas`, `numpy`, `scikit-learn`, `nltk`, `matplotlib`, `seaborn`

## Running the API

1. Start the API server:

```bash
cd backend
python api.py
```

2. The API will be available at `http://localhost:8000`

3. API documentation will be available at `http://localhost:8000/docs`

## Testing

Use the provided test script to verify the API functionality:

```bash
python test_classification_api.py
```

Make sure the API server is running before executing the test script.

## Notes

- The model must be trained before classification can be performed
- NLTK data will be automatically downloaded on first use
- The model uses a built-in dataset of 90 documents (30 per category)
- Training typically takes a few seconds and achieves >95% accuracy
- The model supports three categories: Politics, Business, and Health
