import jsPDF from 'jspdf';
import { toPng } from 'html-to-image';
import { format } from 'date-fns';

export const exportToPDF = async (nodeRef, metadata, meetingId) => {
    if (!nodeRef.current) {
        console.error("No element ref provided for PDF export");
        return;
    }

    try {
        // Capture the flow diagram
        const dataUrl = await toPng(nodeRef.current, { backgroundColor: '#ffffff' });

        const doc = new jsPDF('l', 'mm', 'a4'); // Landscape
        const pageWidth = doc.internal.pageSize.getWidth();
        const pageHeight = doc.internal.pageSize.getHeight();

        // Header
        doc.setFontSize(24);
        doc.setTextColor(63, 81, 181); // Indigo
        doc.text("Meeting Flow Analysis", 14, 20);

        // Metadata
        doc.setFontSize(12);
        doc.setTextColor(100);
        doc.text(`Room: ${metadata.room_name || 'Unknown Room'}`, 14, 30);
        const dateStr = metadata.date ? format(new Date(metadata.date), 'PPpp') : 'N/A';
        doc.text(`Date: ${dateStr}`, 14, 36);

        // Add Image
        const imgProps = doc.getImageProperties(dataUrl);
        const pdfWidth = pageWidth - 28;
        const pdfHeight = (imgProps.height * pdfWidth) / imgProps.width;

        // Scale to fit height if needed
        let finalWidth = pdfWidth;
        let finalHeight = pdfHeight;

        if (finalHeight > (pageHeight - 50)) {
            finalHeight = pageHeight - 50;
            finalWidth = (imgProps.width * finalHeight) / imgProps.height;
        }

        doc.addImage(dataUrl, 'PNG', 14, 45, finalWidth, finalHeight);

        const filenameId = meetingId ? meetingId.slice(0, 8) : 'report';
        doc.save(`Meeting_Flow_${filenameId}.pdf`);
        return true;
    } catch (err) {
        console.error("PDF Export failed", err);
        throw err;
    }
};
