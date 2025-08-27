# Publications Frontend

A modern, responsive web interface for browsing academic publications with advanced search, filtering, and pagination capabilities.

## Features

- **📚 Publication Display**: Clean, card-based layout for publications
- **🔍 Search & Filter**: Search by title/abstract, filter by author
- **📊 Pagination**: Configurable page sizes (10, 25, 50 per page)
- **🔄 Sorting**: Sort by title, date, or authors (ascending/descending)
- **📱 Responsive**: Mobile-friendly design with Bootstrap 5
- **⚡ Fast**: Optimized JavaScript with smooth animations
- **🎨 Modern UI**: Clean design with hover effects and smooth transitions

## Technologies Used

- **HTML5**: Semantic markup
- **CSS3**: Custom styling with animations
- **JavaScript (ES6+)**: Modern JavaScript with classes and async/await
- **Bootstrap 5**: Responsive framework (via CDN)
- **Font Awesome**: Icons (via CDN)

## File Structure

```
frontend/
├── index.html          # Main HTML structure
├── index.css           # Custom CSS styles
├── index.js            # JavaScript functionality
├── server.py           # Simple HTTP server
└── README.md           # This file
```

## Setup & Running

### Prerequisites

1. **Backend API**: Make sure your FastAPI backend is running on `http://localhost:8000`
2. **Modern Browser**: Chrome, Firefox, Safari, or Edge

### Option 1: Using Python HTTP Server (Recommended)

```bash
cd frontend
python server.py
```

Then open your browser to: `http://localhost:3000`

### Option 2: Using Live Server (VS Code Extension)

1. Install the "Live Server" extension in VS Code
2. Right-click on `index.html`
3. Select "Open with Live Server"

### Option 3: Direct File Opening

Simply double-click `index.html` to open it in your browser.

**Note**: Some features may not work properly when opening files directly due to CORS restrictions.

## Usage

### Basic Navigation

1. **View Publications**: Publications are loaded automatically on page load
2. **Navigate Pages**: Use the pagination controls at the bottom
3. **Change Page Size**: Click the page size buttons (10, 25, 50)

### Search & Filtering

1. **Search Publications**: Use the search box to find publications by title or abstract
2. **Filter by Author**: Use the author filter to find publications by specific authors
3. **Press Enter**: Both search and filter support Enter key for quick searching

### Sorting

- **Date (Newest)**: Sort by publication date, newest first (default)
- **Title A-Z**: Sort alphabetically by title
- **Authors A-Z**: Sort alphabetically by first author

### Publication Details

- **Click Title**: Click on any publication title to view more details
- **External Links**: Click on publication links to open in new tabs
- **Responsive Cards**: Cards adapt to different screen sizes

## API Integration

The frontend communicates with your FastAPI backend at `http://localhost:8000`:

- **GET /publications/count**: Total publication count
- **GET /publications**: Paginated publications with filters
- **Query Parameters**: page, size, search, author, sort_by, sort_order

## Customization

### Styling

Edit `index.css` to customize:

- Colors and themes
- Card layouts and animations
- Responsive breakpoints
- Typography and spacing

### Functionality

Edit `index.js` to modify:

- API endpoints
- Search algorithms
- Pagination logic
- Event handling

### Layout

Edit `index.html` to change:

- Page structure
- Bootstrap components
- Icon usage
- Meta information

## Browser Compatibility

- **Chrome**: 60+ ✅
- **Firefox**: 55+ ✅
- **Safari**: 12+ ✅
- **Edge**: 79+ ✅
- **Internet Explorer**: ❌ (Not supported)

## Performance Features

- **Lazy Loading**: Publications load as needed
- **Efficient Rendering**: DOM manipulation optimized
- **Smooth Animations**: CSS transitions for better UX
- **Responsive Images**: Optimized for different screen sizes

## Troubleshooting

### Common Issues

1. **Publications Not Loading**

   - Check if backend API is running on port 8000
   - Check browser console for error messages
   - Verify CORS settings in backend

2. **Search Not Working**

   - Ensure backend search endpoint is functional
   - Check network tab for failed requests
   - Verify search parameters are correct

3. **Styling Issues**
   - Check if Bootstrap CDN is accessible
   - Verify Font Awesome icons are loading
   - Check browser console for CSS errors

### Debug Mode

Open browser developer tools (F12) to:

- View console logs and errors
- Monitor network requests
- Debug JavaScript functionality
- Inspect CSS styles

## Development

### Adding New Features

1. **New Search Filters**: Add to HTML and JavaScript
2. **Additional Sorting**: Extend sort options in JS
3. **Custom Styling**: Add CSS classes and rules
4. **Enhanced UI**: Modify Bootstrap components

### Code Style

- Use consistent indentation (2 spaces)
- Follow ES6+ JavaScript conventions
- Use semantic HTML elements
- Maintain responsive design principles

## License

This project is part of an academic assignment for Information Retrieval coursework.

## Support

For issues or questions:

1. Check the troubleshooting section above
2. Review browser console for error messages
3. Verify backend API functionality
4. Check network connectivity and CORS settings
