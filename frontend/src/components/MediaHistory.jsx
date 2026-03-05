import { useEffect, useState } from 'react';
import axios from 'axios';
import './MediaHistory.css';

const MediaHistory = () => {
    const [history, setHistory] = useState([]);
    const [loading, setLoading] = useState(true);
    const [currentPage, setCurrentPage] = useState(1);
    const [totalPages, setTotalPages] = useState(1);

    // Adjusted limit to 8 to create a clean, symmetrical grid in the dashboard layout
    const limit = 8;

    // Primary data fetch triggered on mount and pagination changes
    useEffect(() => {
        fetchHistory(currentPage);
    }, [currentPage]);

    // Monitor for unresolved background tasks
    useEffect(() => {
        const hasPendingTasks = history.some(item => item.status === 'processing');
        let pollingTimer;

        if (hasPendingTasks) {
            pollingTimer = setTimeout(() => {
                // Fetch silently without triggering the global loading state
                fetchHistory(currentPage, false);
            }, 3000);
        }

        // Cleanup function executes on component unmount or dependency change
        return () => clearTimeout(pollingTimer);
    }, [history, currentPage]);

    const fetchHistory = async (page, showLoading = true) => {
        if (showLoading) setLoading(true);
        try {
            const skip = (page - 1) * limit;
            const response = await axios.get(`http://127.0.0.1:8000/history?skip=${skip}&limit=${limit}`);
            setHistory(response.data.items);
            setTotalPages(Math.ceil(response.data.total / limit));
        } catch (error) {
            console.error("State retrieval failed:", error);
        } finally {
            if (showLoading) setLoading(false);
        }
    };

    const handleNextPage = () => {
        if (currentPage < totalPages) setCurrentPage(currentPage + 1);
    };

    const handlePrevPage = () => {
        if (currentPage > 1) setCurrentPage(currentPage - 1);
    };

    if (loading && history.length === 0) {
        return (
            <div className="history-container" style={{ alignItems: 'center', justifyContent: 'center' }}>
                <div className="spinner large"></div>
                <p style={{ color: '#94a3b8' }}>Initializing Data Layer...</p>
            </div>
        );
    }

    return (
        <div className="history-container">
            <h2>Results:</h2>

            <div className="grid">
                {history.map((item) => (
                    <div key={item.id} className="media-card">

                        {/* Conditional Rendering based on backend processing state */}
                        {(!item.results || item.status === 'processing') ? (
                            <div className="processing-state">
                                <div className="spinner"></div>
                                <h4>Analyzing payload...</h4>
                                <p>File name:  {item.filename}</p>
                            </div>
                        ) : item.status === 'failed' ? (
                            <div className="error-state">
                                <h4>Pipeline Failure</h4>
                                <p>File name: {item.filename}</p>
                            </div>
                        ) : (
                            <>
                                {item.media_type === 'image' && (
                                    <div className="preview-container">
                                        <img src={`http://127.0.0.1:8000/${item.file_path}`} alt="Preview" className="preview-image" />
                                    </div>
                                )}

                                {item.media_type === 'audio' && (
                                    <audio controls className="audio-player" src={`http://127.0.0.1:8000/${item.file_path}`}>
                                        Audio playback not supported.
                                    </audio>
                                )}

                                <h3>File name: {item.filename}</h3>
                                <p>Type: {item.media_type.toUpperCase()}</p>

                                <div className="label-box">
                                    {item.media_type === 'image' ? (
                                        <span><strong>Classification:</strong> {item.results?.detected_label}</span>
                                    ) : (
                                        <span><strong>Summary:</strong> {item.results?.summary}</span>
                                    )}
                                </div>
                            </>
                        )}
                    </div>
                ))}
            </div>

            {/* Render pagination only if dataset exceeds the display limit */}
            {totalPages > 1 && (
                <div className="pagination-controls">
                    <button onClick={handlePrevPage} disabled={currentPage === 1} className="page-btn">◀ Previous</button>
                    <span className="page-info">Page {currentPage} of {totalPages}</span>
                    <button onClick={handleNextPage} disabled={currentPage === totalPages} className="page-btn">Next ▶</button>
                </div>
            )}
        </div>
    );
};

export default MediaHistory;