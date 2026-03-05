import { useState } from 'react';
import MediaHistory from './components/MediaHistory';
import MediaUpload from './components/MediaUpload';
import './App.css';
import axios from 'axios';

function App() {
  const [refreshKey, setRefreshKey] = useState(0);

  const handleRefresh = () => {
      setRefreshKey(oldKey => oldKey + 1);
  };

  const handleClearAll = async () => {
    if (window.confirm("Are you sure? This will permanently delete all processed data.")) {
        try {
            const response = await axios.delete('http://127.0.0.1:8000/clear-history');
            if (response.status === 200) {
                handleRefresh();
            }
        } catch (error) {
            console.error("Deletion synchronization failed:", error);
            alert("The UI will refresh to attempt state synchronization.");
            handleRefresh();
        }
    }
  };

  return (
    <div className="app-wrapper">
      {/* CENTER TOP HEADER */}
      <header className="top-header">
        <h1>Intelligent Media Hub</h1>
      </header>

      {/* TWO-COLUMN LAYOUT */}
      <div className="main-layout">

        {/* LEFT SIDEBAR */}
        <aside className="sidebar">
          {/* Upload and Clear button are now tightly grouped here */}
          <div className="controls-group">
            <MediaUpload onUploadSuccess={handleRefresh} />
            <button onClick={handleClearAll} className="clear-btn">
                Clear History
            </button>
          </div>
        </aside>

        {/* RIGHT MAIN PANEL */}
        <main className="content-area">
          <MediaHistory key={refreshKey}/>
        </main>

      </div>
    </div>
  );
}

export default App;