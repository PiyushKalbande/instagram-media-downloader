// 1. Elements selection
    const form = document.getElementById('downloadForm');
    const btn = document.getElementById('submitBtn');
    const btnText = document.getElementById('btnText');
    const btnSpinner = document.getElementById('btnSpinner');
    const loaderBox = document.getElementById('loaderBox');
    const urlInput = document.getElementById('url');

    // Common function UI update karne ke liye
    function showLoadingUI(isMass = false) {
      btn.disabled = true;
      btnText.innerText = isMass ? " Processing Heavy Download..." : " Working...";
      btnSpinner.classList.remove('d-none');
      loaderBox.style.display = "block";
    }

    // index.html ki script mein ye change karein
    function cancelDownload() {
        if(confirm("Stop download and clear temporary files?")) {
            // UI ko update karein
            btnText.innerText = " Stopping...";
            
            // Backend route ko call karein jo process kill karega
            window.location.href = "/cancel-download";
        }
    }

    // --- AUTO-SUBMIT LOGIC (Jab warning page se redirect hokar aaye) ---
    window.addEventListener('DOMContentLoaded', () => {
        const urlParams = new URLSearchParams(window.location.search);
        const autoUrl = urlParams.get('url');
        const isConfirmed = urlParams.get('confirmed');

        if (autoUrl && isConfirmed === 'true') {
            // URL field mein URL auto-fill karo
            urlInput.value = autoUrl;

            // Form mein hidden "confirmed" field add karo taaki Flask ko pata chale
            const hiddenConfirm = document.createElement('input');
            hiddenConfirm.type = 'hidden';
            hiddenConfirm.name = 'confirmed';
            hiddenConfirm.value = 'true';
            form.appendChild(hiddenConfirm);

            // UI update karo
            showLoadingUI(true);

            // Chhota sa delay taaki browser page ko sahi se process karle, phir submit
            setTimeout(() => {
                form.submit();
            }, 500);
        }
    });

    // --- MANUAL SUBMIT LOGIC (Normal user click) ---
    form.onsubmit = function() {
      showLoadingUI(false);
      return true; 
    };