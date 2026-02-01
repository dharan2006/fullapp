import { useState, useEffect, useCallback } from 'react';
import { getMeeting, shareMeeting } from '../services/api';

export const useMeetingData = (meetingId) => {
    const [loading, setLoading] = useState(true);
    const [result, setResult] = useState(null);
    const [error, setError] = useState(null);
    const [shareUrl, setShareUrl] = useState('');
    const [isGeneratingLink, setIsGeneratingLink] = useState(false);
    const [retryCount, setRetryCount] = useState(0);

    const loadMeeting = useCallback(async () => {
        if (!meetingId) {
            setError('No meeting ID provided');
            setLoading(false);
            return;
        }

        setLoading(true);
        setError(null);

        try {
            const params = new URLSearchParams(window.location.search);
            const token = params.get('token');
            const data = await getMeeting(meetingId, token);
            setResult(data);
            setRetryCount(0);
        } catch (err) {
            console.error('Failed to load meeting:', err);

            // Handle specific error cases
            if (err.response?.status === 403) {
                setError("Access Denied: You need a valid link to view this meeting.");
            } else if (err.response?.status === 404) {
                setError("Meeting not found. It may have been deleted.");
            } else if (err.response?.status === 410) {
                setError("This share link has expired. Please request a new one.");
            } else if (err.response?.status === 401) {
                setError("Access token required. Please use a share link.");
            } else if (err.response?.status >= 500) {
                setError("Server error. Please try again later.");
            } else if (err.code === 'ECONNREFUSED' || err.message?.includes('Network')) {
                setError("Cannot connect to server. Is the API running?");
            } else {
                setError("Failed to load meeting. Please try again.");
            }
        } finally {
            setLoading(false);
        }
    }, [meetingId]);

    useEffect(() => {
        loadMeeting();
    }, [loadMeeting]);

    // Auto-refresh for processing status
    useEffect(() => {
        if (result?.status === 'processing') {
            const timer = setInterval(() => {
                setRetryCount(prev => prev + 1);
                loadMeeting();
            }, 3000);

            // Stop after 60 retries (3 minutes)
            if (retryCount > 60) {
                clearInterval(timer);
                setError("Processing is taking longer than expected. Please refresh the page later.");
            }

            return () => clearInterval(timer);
        }
    }, [result?.status, retryCount, loadMeeting]);

    const generateShareLink = async (days = 7) => {
        if (!meetingId) return null;

        setIsGeneratingLink(true);
        try {
            const data = await shareMeeting(meetingId, days);
            const fullUrl = `${window.location.origin}/meeting/${meetingId}?token=${data.share_token}`;
            setShareUrl(fullUrl);
            return fullUrl;
        } catch (err) {
            console.error("Share failed", err);
            throw new Error("Failed to generate share link");
        } finally {
            setIsGeneratingLink(false);
        }
    };

    const refresh = useCallback(() => {
        loadMeeting();
    }, [loadMeeting]);

    return {
        loading,
        result,
        error,
        shareUrl,
        isGeneratingLink,
        generateShareLink,
        refresh,
        retryCount
    };
};
