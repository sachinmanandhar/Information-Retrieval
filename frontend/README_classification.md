# Document Classification Page

This document describes the new classification functionality added to the frontend.

## Overview

The classification page provides a user-friendly interface for:

1. **Training** the document classification model
2. **Classifying** new documents into categories (Politics, Business, Health)
3. **Monitoring** model status and performance

## Features

### 1. Tab Navigation

- **Publications Tab**: Original publications search and listing functionality
- **Classification Tab**: New document classification interface

### 2. Model Training Section

- **Simple Training**: Single button to train the model with optimized default settings
- **Default Parameters**:
  - NLTK enabled for advanced text processing
  - Stop word removal enabled
  - Lemmatization enabled
  - Test size: 20%
  - Random seed: 42
- **Real-time Feedback**: Training status and results display

### 3. Document Classification Section

- **Text Input**: Large textarea for document input
- **Preprocessing Option**: Toggle to include preprocessed text in results
- **Results Display**:
  - Predicted category with color-coded badge
  - Confidence score
  - Probability distribution for all categories
  - Preprocessed text (optional)

### 4. Model Status Section

- **Current Status**: Shows if model is trained or not
- **Model Information**: Categories, document count, NLTK status
- **Dynamic Updates**: Automatically updates after training

## Usage Instructions

### Step 1: Train the Model

1. Navigate to the **Classification** tab
2. Click **"Train Model"** button
3. Wait for training to complete
4. View training accuracy and model information

### Step 2: Classify Documents

1. Ensure the model is trained (classify button will be enabled)
2. Enter text in the document input field
3. Optionally check "Include preprocessed text"
4. Click **"Classify Document"** button
5. View classification results with confidence scores

### Step 3: Use Sample Documents

- Click on any sample document to automatically populate the input field
- Samples are provided for each category (Politics, Business, Health)

## API Integration

The classification page integrates with the backend classification APIs:

- `POST /classify/train` - Train the model
- `POST /classify/document` - Classify a document
- `GET /classify/status` - Check model status

## UI Components

### Training Parameters

- Single training button with optimized default settings
- No configuration required - just click and train

### Results Display

- Color-coded category badges
- Progress bars for probability visualization
- Responsive layout for mobile devices

### Status Indicators

- Loading spinners during training
- Success/error alerts
- Real-time status updates

## Styling

The classification page uses:

- **Bootstrap 5** for responsive layout
- **Font Awesome** for icons
- **Custom CSS** for enhanced visual effects
- **Color coding** for different categories:
  - Politics: Red
  - Business: Green
  - Health: Blue

## Responsive Design

- **Desktop**: Two-column layout for training and classification
- **Mobile**: Single-column layout with proper spacing
- **Tablet**: Adaptive layout that adjusts to screen size

## Error Handling

- **Training Errors**: Displayed with clear error messages
- **Classification Errors**: Shown in results section
- **API Errors**: Graceful fallback with user-friendly messages
- **Validation**: Input validation for empty text

## Browser Compatibility

- Modern browsers (Chrome, Firefox, Safari, Edge)
- Mobile browsers (iOS Safari, Chrome Mobile)
- Requires JavaScript enabled
- Requires internet connection for CDN resources

## Testing

To test the classification functionality:

1. Start the backend API server
2. Open the main page and click the **Classification** tab
3. Train the model with default parameters
4. Use sample documents or enter custom text
5. Verify classification results and confidence scores

## Troubleshooting

### Common Issues:

- **Model not trained**: Train the model before classification
- **API connection error**: Ensure backend is running on localhost:8000
- **Training fails**: Check backend logs for detailed error information
- **Classification fails**: Verify text input is not empty

### Debug Information:

- Check browser console for JavaScript errors
- Verify API endpoints are accessible
- Confirm backend classification service is working
