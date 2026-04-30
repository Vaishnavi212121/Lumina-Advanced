document.addEventListener('DOMContentLoaded', () => {
    const fileInput = document.getElementById('fileInput');
    const canvas = document.getElementById('imageCanvas');
    const ctx = canvas.getContext('2d', { willReadFrequently: true });
    const uploadPlaceholder = document.getElementById('uploadPlaceholder');
    const loadingOverlay = document.getElementById('loadingOverlay');
    
    // Sliders
    const brightnessSlider = document.getElementById('brightness');
    const contrastSlider = document.getElementById('contrast');
    const saturationSlider = document.getElementById('saturation');
    const hueSlider = document.getElementById('hue');
    const blurSlider = document.getElementById('blur');
    
    // Value Labels
    const brightnessVal = document.getElementById('brightnessVal');
    const contrastVal = document.getElementById('contrastVal');
    const saturationVal = document.getElementById('saturationVal');
    const hueVal = document.getElementById('hueVal');
    const blurVal = document.getElementById('blurVal');
    
    // Buttons
    const filterBtns = document.querySelectorAll('.filter-btn');
    const resetBtn = document.getElementById('resetBtn');
    const downloadBtn = document.getElementById('downloadBtn');
    const compareBtn = document.getElementById('compareBtn');
    const aiBtn = document.getElementById('aiBtn');

    let originalFile = null;
    let originalImageObj = null;
    let lastProcessedImageSrc = null;
    let currentFilter = '';
    let aiEnabled = false;

    // Debounce function for sliders to avoid spamming the backend
    let debounceTimer;
    function debounce(func, delay) {
        return function() {
            const context = this;
            const args = arguments;
            clearTimeout(debounceTimer);
            debounceTimer = setTimeout(() => func.apply(context, args), delay);
        };
    }

    // File Upload Handler
    fileInput.addEventListener('change', function(e) {
        const file = e.target.files[0];
        if (!file) return;

        originalFile = file;

        const reader = new FileReader();
        reader.onload = function(event) {
            const img = new Image();
            img.onload = function() {
                originalImageObj = img;
                
                // Downscale for backend processing speed if image is huge
                const MAX_WIDTH = 1200; 
                const MAX_HEIGHT = 1200;
                
                let width = img.width;
                let height = img.height;

                if (width > height) {
                    if (width > MAX_WIDTH) {
                        height *= MAX_WIDTH / width;
                        width = MAX_WIDTH;
                    }
                } else {
                    if (height > MAX_HEIGHT) {
                        width *= MAX_HEIGHT / height;
                        height = MAX_HEIGHT;
                    }
                }

                canvas.width = Math.floor(width);
                canvas.height = Math.floor(height);
                
                ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
                
                resetAdjustments();
                
                uploadPlaceholder.classList.add('hidden');
                canvas.classList.add('active');
                compareBtn.classList.remove('hidden');
            }
            img.src = event.target.result;
        }
        reader.readAsDataURL(file);
    });

    function resetAdjustments() {
        brightnessSlider.value = 0;
        contrastSlider.value = 0;
        saturationSlider.value = 0;
        hueSlider.value = 0;
        blurSlider.value = 0;
        aiEnabled = false;
        
        updateValLabels();
        updateSliderBackgrounds();
        
        currentFilter = '';
        filterBtns.forEach(btn => btn.classList.remove('active'));
        
        if (aiBtn) {
            aiBtn.classList.remove('active');
            aiBtn.innerHTML = '<ion-icon name="hardware-chip-outline"></ion-icon> AI Analysis';
        }
        
        if (originalImageObj) {
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            ctx.drawImage(originalImageObj, 0, 0, canvas.width, canvas.height);
            lastProcessedImageSrc = null;
        }
    }

    function updateValLabels() {
        brightnessVal.textContent = brightnessSlider.value;
        contrastVal.textContent = contrastSlider.value;
        saturationVal.textContent = saturationSlider.value;
        hueVal.textContent = hueSlider.value + '°';
        blurVal.textContent = blurSlider.value;
    }

    function updateSliderBackgrounds() {
        [brightnessSlider, contrastSlider, saturationSlider, hueSlider, blurSlider].forEach(slider => {
            const min = parseFloat(slider.min);
            const max = parseFloat(slider.max);
            const val = parseFloat(slider.value);
            const percentage = ((val - min) / (max - min)) * 100;
            slider.style.background = `linear-gradient(to right, var(--accent) ${percentage}%, rgba(255, 255, 255, 0.1) ${percentage}%)`;
        });
    }

    const applyChanges = debounce(async () => {
        if (!originalFile) return;

        loadingOverlay.classList.remove('hidden');

        const formData = new FormData();
        formData.append('image', originalFile);
        
        const adjustments = {
            brightness: brightnessSlider.value,
            contrast: contrastSlider.value,
            saturation: saturationSlider.value,
            hue: hueSlider.value,
            blur: blurSlider.value,
            filter: currentFilter,
            ai_analyze: aiEnabled
        };
        
        formData.append('adjustments', JSON.stringify(adjustments));

        try {
            const response = await fetch('http://localhost:5000/process', {
                method: 'POST',
                body: formData
            });
            
            if (!response.ok) throw new Error('Server returned an error');
            
            const data = await response.json();
            
            if (data.status === 'success') {
                lastProcessedImageSrc = data.image;
                const img = new Image();
                img.onload = function() {
                    ctx.clearRect(0, 0, canvas.width, canvas.height);
                    ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
                    loadingOverlay.classList.add('hidden');
                };
                img.src = data.image;
            } else {
                alert('Error processing image: ' + data.error);
                loadingOverlay.classList.add('hidden');
            }
        } catch (error) {
            console.error(error);
            loadingOverlay.classList.add('hidden');
            // Silent catch to prevent annoying alerts, but log it
        }
    }, 500);

    [brightnessSlider, contrastSlider, saturationSlider, hueSlider, blurSlider].forEach(slider => {
        slider.addEventListener('input', () => {
            updateValLabels();
            updateSliderBackgrounds();
            applyChanges();
        });
    });

    filterBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            filterBtns.forEach(b => b.classList.remove('active'));
            
            if (currentFilter === btn.dataset.filter) {
                currentFilter = ''; 
            } else {
                currentFilter = btn.dataset.filter;
                btn.classList.add('active');
            }
            applyChanges();
        });
    });
    
    if (aiBtn) {
        aiBtn.addEventListener('click', () => {
            aiEnabled = !aiEnabled;
            if (aiEnabled) {
                aiBtn.classList.add('active');
                aiBtn.innerHTML = '<ion-icon name="hardware-chip"></ion-icon> AI Active';
            } else {
                aiBtn.classList.remove('active');
                aiBtn.innerHTML = '<ion-icon name="hardware-chip-outline"></ion-icon> AI Analysis';
            }
            applyChanges();
        });
    }

    resetBtn.addEventListener('click', () => {
        if (!originalFile) return;
        resetAdjustments();
    });

    // Compare Button functionality
    compareBtn.addEventListener('mousedown', () => {
        if (!originalImageObj) return;
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        ctx.drawImage(originalImageObj, 0, 0, canvas.width, canvas.height);
    });
    
    const restoreProcessedImage = () => {
        if (!lastProcessedImageSrc) {
            if (originalImageObj) {
                ctx.clearRect(0, 0, canvas.width, canvas.height);
                ctx.drawImage(originalImageObj, 0, 0, canvas.width, canvas.height);
            }
            return;
        }
        const img = new Image();
        img.onload = function() {
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
        };
        img.src = lastProcessedImageSrc;
    };

    compareBtn.addEventListener('mouseup', restoreProcessedImage);
    compareBtn.addEventListener('mouseleave', restoreProcessedImage);

    downloadBtn.addEventListener('click', () => {
        if (!originalFile) return;
        const link = document.createElement('a');
        link.download = 'lumina-advanced.png';
        link.href = canvas.toDataURL('image/png');
        link.click();
    });
    
    // Initialize slider backgrounds on load
    updateSliderBackgrounds();
});
