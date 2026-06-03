# Frontend Setup Guide

This guide will help you set up and run the React frontend for the AI Resume & Interview POC.

## Prerequisites

- Node.js 14+ and npm installed
- Python backend running on `http://localhost:8501`
- Git (optional)

## Quick Start

### 1. Navigate to Frontend Directory
```bash
cd frontend
```

### 2. Install Dependencies
```bash
npm install
```

This will install all required packages including:
- react and react-dom
- react-router-dom for routing
- axios for API calls
- tailwindcss for styling

### 3. Configure Backend URL
Edit `frontend/.env`:
```env
REACT_APP_API_BASE_URL=http://localhost:8501
```

If your backend runs on a different port, update the URL accordingly.

### 4. Start Development Server
```bash
npm start
```

The application will automatically open at `http://localhost:3000`

## Development Workflow

### Creating a New Component
1. Create file in `src/components/`
2. Export the component
3. Import in parent component

Example:
```javascript
// src/components/MyComponent.js
import React from 'react';
import './MyComponent.css';

function MyComponent() {
  return <div>My Component</div>;
}

export default MyComponent;
```

### Adding a New Page
1. Create file in `src/pages/`
2. Add route in `src/App.js`
3. Add navigation link in `src/components/Navigation.js`

### Adding API Calls
1. Add method in `src/services/api.js`
2. Import service in component
3. Use in useEffect or event handler

## Project Structure Explained

### `/src/components`
Reusable UI components used across pages:
- `Navigation.js` - Top navigation bar
- `FileUpload.js` - File upload component
- `Card.js` - Card wrapper

### `/src/pages`
Full page components:
- `Home.js` - Landing page
- `ResumeAnalysis.js` - Resume vs JD analysis
- `ATSScore.js` - ATS compatibility scoring
- `MockInterview.js` - Interview practice

### `/src/services`
API integration:
- `api.js` - Axios client and API methods

### `/public`
Static files served as-is:
- `index.html` - HTML template

## Styling

The project uses:
- **CSS Modules** - Component-specific styles
- **Tailwind CSS** - Utility-first CSS framework
- **Custom CSS** - Global styles in `index.css`

## Common Tasks

### Add a New Package
```bash
npm install package-name
```

### Build for Production
```bash
npm run build
```

This creates an optimized build in the `build/` directory.

### Run Tests
```bash
npm test
```

### Eject Configuration (Advanced)
```bash
npm eject
```

⚠️ This is irreversible! Only do this if you need full control over configuration.

## Troubleshooting

### Port 3000 Already in Use
```bash
# Find and kill process using port 3000
# On Windows:
netstat -ano | findstr :3000
taskkill /PID <PID> /F

# On macOS/Linux:
lsof -ti:3000 | xargs kill -9
```

### Module Not Found Errors
```bash
# Clear node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

### API Connection Errors
1. Verify backend is running on correct port
2. Check REACT_APP_API_BASE_URL in .env
3. Check browser console for CORS errors
4. Add CORS headers to backend if needed

### Hot Reload Not Working
- Restart development server: `npm start`
- Clear browser cache
- Check file permissions

## Environment Variables

Create `.env` file in frontend directory:

```env
# Backend API URL
REACT_APP_API_BASE_URL=http://localhost:8501

# Optional: Enable debug logging
REACT_APP_DEBUG=true
```

## Deployment

### Build Optimized Production Bundle
```bash
npm run build
```

### Deploy to Vercel
```bash
npm install -g vercel
vercel
```

### Deploy to Netlify
1. Push code to GitHub
2. Connect repository to Netlify
3. Set build command: `npm run build`
4. Set publish directory: `build`

## Performance Tips

1. **Code Splitting** - Routes are automatically split
2. **Lazy Loading** - Load components on demand
3. **Optimization** - Use React.memo for expensive components
4. **Profiling** - Use React DevTools Profiler

## Resources

- [React Documentation](https://react.dev)
- [React Router](https://reactrouter.com)
- [Axios Documentation](https://axios-http.com)
- [Tailwind CSS](https://tailwindcss.com)

## Support

For issues or questions:
1. Check existing GitHub issues
2. Check browser console for errors
3. Review backend logs
4. Check network tab in DevTools
