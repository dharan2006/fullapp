import React, { useState } from 'react';
import { X, Copy, Check, Link2, Mail, Clock } from 'lucide-react';

const ShareDialog = ({ isOpen, onClose, shareUrl }) => {
    const [copied, setCopied] = useState(false);

    if (!isOpen) return null;

    const handleCopy = async () => {
        try {
            await navigator.clipboard.writeText(shareUrl);
            setCopied(true);
            setTimeout(() => setCopied(false), 2000);
        } catch (err) {
            console.error('Failed to copy:', err);
        }
    };

    const handleEmailShare = () => {
        const subject = encodeURIComponent('Meeting Analysis Report');
        const body = encodeURIComponent(`Check out this meeting analysis:\n\n${shareUrl}`);
        window.open(`mailto:?subject=${subject}&body=${body}`);
    };

    return (
        <div className="fixed inset-0 z-[200] flex items-center justify-center p-4">
            {/* Backdrop */}
            <div
                className="absolute inset-0 bg-black/40 backdrop-blur-sm"
                onClick={onClose}
            />

            {/* Dialog */}
            <div className="relative bg-white rounded-3xl shadow-2xl max-w-md w-full overflow-hidden animate-in fade-in zoom-in duration-200">
                {/* Decorative Header */}
                <div className="bg-gradient-to-r from-[#ff0071] to-[#ff4d9d] p-6 text-white relative overflow-hidden">
                    <div className="absolute top-0 right-0 w-32 h-32 bg-white/10 rounded-full -translate-y-1/2 translate-x-1/2" />
                    <div className="absolute bottom-0 left-0 w-24 h-24 bg-white/10 rounded-full translate-y-1/2 -translate-x-1/2" />

                    <div className="relative">
                        <div className="flex items-center justify-between mb-2">
                            <div className="flex items-center gap-2">
                                <Link2 size={20} />
                                <h2 className="text-lg font-bold">Share Report</h2>
                            </div>
                            <button
                                onClick={onClose}
                                className="p-1.5 hover:bg-white/20 rounded-lg transition-colors"
                            >
                                <X size={18} />
                            </button>
                        </div>
                        <p className="text-white/80 text-sm">
                            Share this analysis with your team
                        </p>
                    </div>
                </div>

                {/* Content */}
                <div className="p-6 space-y-5">
                    {/* URL Input */}
                    <div>
                        <label className="block text-sm font-medium text-neutral-600 mb-2">
                            Share Link
                        </label>
                        <div className="flex gap-2">
                            <input
                                type="text"
                                value={shareUrl || 'Generating link...'}
                                readOnly
                                className="flex-1 px-4 py-3 bg-neutral-50 border border-neutral-200 rounded-xl text-sm text-neutral-700 font-mono truncate"
                            />
                            <button
                                onClick={handleCopy}
                                disabled={!shareUrl}
                                className={`px-4 py-3 rounded-xl font-medium text-sm transition-all flex items-center gap-2 ${copied
                                        ? 'bg-emerald-100 text-emerald-600'
                                        : 'bg-neutral-100 text-neutral-600 hover:bg-neutral-200'
                                    }`}
                            >
                                {copied ? <Check size={16} /> : <Copy size={16} />}
                                {copied ? 'Copied!' : 'Copy'}
                            </button>
                        </div>
                    </div>

                    {/* Expiry Info */}
                    <div className="flex items-center gap-2 text-sm text-neutral-500 bg-amber-50 px-4 py-3 rounded-xl border border-amber-100">
                        <Clock size={16} className="text-amber-500" />
                        <span>Link expires in <strong className="text-amber-600">7 days</strong></span>
                    </div>

                    {/* Share Options */}
                    <div className="space-y-2">
                        <label className="block text-sm font-medium text-neutral-600 mb-2">
                            Quick Share
                        </label>
                        <button
                            onClick={handleEmailShare}
                            className="w-full flex items-center gap-3 px-4 py-3 bg-neutral-50 hover:bg-neutral-100 border border-neutral-200 rounded-xl transition-colors text-left"
                        >
                            <div className="w-10 h-10 rounded-lg bg-blue-100 flex items-center justify-center">
                                <Mail size={18} className="text-blue-600" />
                            </div>
                            <div>
                                <p className="font-medium text-neutral-700">Share via Email</p>
                                <p className="text-xs text-neutral-400">Opens your email client</p>
                            </div>
                        </button>
                    </div>
                </div>

                {/* Footer */}
                <div className="px-6 pb-6">
                    <button
                        onClick={onClose}
                        className="w-full py-3 bg-neutral-100 hover:bg-neutral-200 text-neutral-700 font-medium rounded-xl transition-colors"
                    >
                        Done
                    </button>
                </div>
            </div>
        </div>
    );
};

export default ShareDialog;
