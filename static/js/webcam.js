// Fungsi umum untuk mengaktifkan webcam dan mengambil snapshot sebagai base64

async function startCamera(videoElement) {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({
            video: { width: 480, height: 360, facingMode: "user" },
        });
        videoElement.srcObject = stream;
        return stream;
    } catch (err) {
        alert("Tidak bisa mengakses kamera: " + err.message);
        throw err;
    }
}

function captureImage(videoElement, canvasElement) {
    const ctx = canvasElement.getContext("2d");
    canvasElement.width = videoElement.videoWidth;
    canvasElement.height = videoElement.videoHeight;
    ctx.drawImage(videoElement, 0, 0, canvasElement.width, canvasElement.height);
    return canvasElement.toDataURL("image/jpeg", 0.9);
}
