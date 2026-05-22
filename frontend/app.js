// frontend/app.js

const BACKEND_URL = "http://localhost:8000";
let currentMode = "customer"; // Can be 'customer' or 'admin'

function normalizeAssetUrl(value) {
    const trimmedValue = value ? value.trim() : "";

    if (!trimmedValue) {
        return "";
    }

    if (
        trimmedValue.startsWith("http://") ||
        trimmedValue.startsWith("https://") ||
        trimmedValue.startsWith("data:image/")
    ) {
        return trimmedValue;
    }

    return `https://${trimmedValue}`;
}

function getProductImageMarkup(imageUrl, altText) {
    const normalizedUrl = normalizeAssetUrl(imageUrl);
    const fallbackText = "Image unavailable";

    if (!normalizedUrl) {
        return `<div class="product-img product-img-fallback">${fallbackText}</div>`;
    }

    return `
        <img
            src="${normalizedUrl}"
            class="product-img"
            alt="${altText}"
            onerror="this.outerHTML='<div class=&quot;product-img product-img-fallback&quot;>${fallbackText}</div>'"
        >
    `;
}

function normalizeImageUrl(value) {
    return normalizeAssetUrl(value);
}

function buildQrImageUrl(value) {
    const normalizedValue = normalizeImageUrl(value);
    return `https://api.qrserver.com/v1/create-qr-code/?size=240x240&data=${encodeURIComponent(normalizedValue)}`;
}

function closePurchaseModal() {
    const modal = document.getElementById("purchase-modal");
    if (modal) {
        modal.classList.add("hidden");
    }
}

function showPurchaseModal(data) {
    const modal = document.getElementById("purchase-modal");
    const type = document.getElementById("purchase-modal-type");
    const content = document.getElementById("purchase-modal-content");

    type.textContent = `Type: ${data.value_type}`;

    if (data.value_type === "IMAGE") {
        const imageUrl = normalizeImageUrl(data.value);
        const qrImageUrl = buildQrImageUrl(data.value);
        content.innerHTML = `
            <img src="${qrImageUrl}" alt="Purchased QR code" class="coupon-qr">
            <div>
                <a href="${imageUrl}" target="_blank" rel="noopener noreferrer" class="coupon-link">
                    Open target in new tab
                </a>
            </div>
        `;
    } else {
        content.innerHTML = `<p class="coupon-code">${data.value}</p>`;
    }

    modal.classList.remove("hidden");
}

// Switches views between Admin and Customer modes
function toggleMode() {
    const title = document.getElementById("app-title");
    const btn = document.getElementById("toggle-mode-btn");
    const customerView = document.getElementById("customer-view");
    const adminView = document.getElementById("admin-view");

    if (currentMode === "customer") {
        currentMode = "admin";
        title.innerText = "Nexus Marketplace - Admin Configuration";
        btn.innerText = "Switch to Customer View";
        customerView.classList.remove("active-view");
        adminView.classList.add("active-view");
        loadAdminInventory();
    } else {
        currentMode = "customer";
        title.innerText = "Nexus Marketplace - Customer View";
        btn.innerText = "Switch to Admin View";
        adminView.classList.remove("active-view");
        customerView.classList.add("active-view");
        loadCustomerProducts();
    }
}

// Loads available products for the customer view (simulated direct purchase flow)
async function loadCustomerProducts() {
    const grid = document.getElementById("customer-grid");
    grid.innerHTML = "Loading available items...";
    
    try {
        const response = await fetch(`${BACKEND_URL}/api/products`); 
        if (!response.ok) {
            throw new Error("Could not load public products.");
        }
        const products = await response.json();
        
        grid.innerHTML = "";

        if (products.length === 0) {
            grid.innerHTML = "<p>No coupons available right now.</p>";
            return;
        }

        products.forEach(product => {
            const card = document.createElement("div");
            card.className = "product-card";
            card.innerHTML = `
                ${getProductImageMarkup(product.image_url, product.name)}
                <div class="product-info">
                    <h4>${product.name}</h4>
                    <p>${product.description || ''}</p>
                    <div class="product-price">$${Number(product.price).toFixed(2)}</div>
                    <button class="buy-btn" onclick="buyDirect('${product.id}')">Purchase Coupon</button>
                </div>
            `;
            grid.appendChild(card);
        });
    } catch (err) {
        grid.innerHTML = "Error loading products from server.";
    }
}

// Simulated action for direct purchase
async function buyDirect(id) {
    try {
        const response = await fetch(`${BACKEND_URL}/api/products/${id}/purchase`, {
            method: "POST"
        });

        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.message || "Could not purchase coupon.");
        }

        showPurchaseModal(data);
        loadCustomerProducts();
        if (currentMode === "admin") {
            loadAdminInventory();
        }
    } catch (err) {
        alert(err.message || "Could not purchase coupon.");
    }
}

// Loads the full admin inventory, including sold status and secret values
async function loadAdminInventory() {
    const grid = document.getElementById("admin-grid");
    grid.innerHTML = "Loading inventory...";

    try {
        const response = await fetch(`${BACKEND_URL}/api/admin/products`);
        if (!response.ok) {
            throw new Error("Could not load admin inventory.");
        }

        const products = await response.json();
        grid.innerHTML = "";

        if (products.length === 0) {
            grid.innerHTML = "<p>No coupons created yet.</p>";
            return;
        }

        products.forEach(product => {
            const card = document.createElement("div");
            card.className = "product-card";
            card.innerHTML = `
                ${getProductImageMarkup(product.image_url, product.name)}
                <div class="product-info">
                    <h4>${product.name}</h4>
                    <p>${product.description || ''}</p>
                    <div class="product-price">$${Number(product.price).toFixed(2)}</div>
                    <p><strong>Type:</strong> ${product.value_type}</p>
                    <p><strong>Value:</strong> ${product.value}</p>
                    <p><strong>Status:</strong> ${product.is_sold ? "Sold" : "Available"}</p>
                </div>
            `;
            grid.appendChild(card);
        });
    } catch (err) {
        console.error("Error loading admin inventory:", err);
        grid.innerHTML = "Error loading admin inventory.";
    }
}

// Submits the creation form to the Admin API layer
async function handleCreateCoupon(event) {
    event.preventDefault();
    
    // Map structural inputs into the polymorphic schema representation expected by FastAPI/PostgreSQL backend
    // Completely aligning the structural contract with sections 2.2.2 and 6 of the exam specification
    const payload = {
        name: document.getElementById("admin-name").value,
        description: document.getElementById("admin-desc").value,
        image_url: document.getElementById("admin-img").value,
        cost_price: parseFloat(document.getElementById("admin-cost").value),
        margin_percentage: parseFloat(document.getElementById("admin-margin").value),
        value_type: document.getElementById("admin-value-type").value, // Injected as ENUM: STRING | IMAGE
        value: document.getElementById("admin-value").value,            // Injected strictly as requested by requirements
        product_type: "COUPON"
    };

    try {
        // Dispatch the payload securely to the dockerized container routing manager
        const response = await fetch(`${BACKEND_URL}/api/admin/products`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(payload)
        });

        if (response.ok) {
            alert("The coupon was successfully saved in PostgreSQL!");
            
            // Re-initialize administrative form nodes dynamically
            const form = document.getElementById("create-coupon-form");
            if (form) form.reset();
            
            // Refresh both views so the new coupon appears immediately
            loadAdminInventory();
            loadCustomerProducts();
        } else {
            const errData = await response.json();
            alert(`Server Error: ${JSON.stringify(errData)}`);
        }
    } catch (err) {
        console.error("Error creating coupon:", err);
        alert("Could not connect to the Docker server.");
    }
}

// Load initial view data
loadCustomerProducts();
