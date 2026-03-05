import { useState } from 'react';
import axios from 'axios';
import './MediaUpload.css';

const MediaUpload = ({ onUploadSuccess }) => {
    const [file, setFile] = useState(null);
    const [uploading, setUploading] = useState(false);

    const handleFileChange = (e) => setFile(e.target.files[0]);

    const handleUpload = async () => {
        if (!file) return;
        setUploading(true);

        // Construct FormData payload for binary file transmission
        const formData = new FormData();
        formData.append('file', file);

        try {
            await axios.post('http://127.0.0.1:8000/upload', formData);
            setFile(null);
            // Trigger parent component refresh via callback
            if (onUploadSuccess) onUploadSuccess();
        } catch (error) {
            console.error("Upload transmission failed:", error);
        } finally {
            setUploading(false);
        }
    };

    return (
        <div className="upload-card">
            <h3>Upload Media</h3>

            <div className="button-group">
                <label className="custom-file-upload">
                    <input type="file" onChange={handleFileChange} accept=".jpg,.png,.txt,.jpeg,.wav,.mp3,.flac" />
                    {file ? file.name : "Select File"}
                </label>

                <button
                    className="analyze-btn"
                    onClick={handleUpload}
                    disabled={!file || uploading}
                >
                    {uploading ? (
                        <div className="btn-content">
                            <div className="spinner"></div>
                            <span>Uploading...</span>
                        </div>
                    ) : (
                        "Analyze"
                    )}
                </button>
            </div>
        </div>
    );
};

export default MediaUpload;