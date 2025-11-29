// Mobile menu toggle
const mobileMenuBtn = document.getElementById('mobileMenuBtn');
const mobileMenu = document.getElementById('mobileMenu');
mobileMenuBtn.addEventListener('click', () => {
mobileMenu.classList.toggle('hidden');
});

// Mobile submenu toggle
document.querySelectorAll('.toggle-submenu').forEach(btn => {
btn.addEventListener('click', () => {
    const ul = btn.nextElementSibling;
    ul.classList.toggle('hidden');
});
});

// Language toggle
const langBtn = document.getElementById('langToggle');
let lang = 'vi';
langBtn.addEventListener('click', () => {
lang = lang === 'vi' ? 'en' : 'vi';
alert('Switch to ' + lang.toUpperCase());
// Thực tế bạn có thể dùng js để thay đổi text hoặc load file JSON song ngữ
});

async function loadPackages() {
try {
    const res = await fetch('/api/packages');
    const data = await res.json();
    const container = document.getElementById('packages-container');
    container.innerHTML = ''; // xóa text "Đang tải"

    if (!data.packages || data.packages.length === 0) {
    container.innerHTML = '<div class="p-6 bg-white rounded-xl border">(Chưa có dữ liệu gói)</div>';
    return;
    }

    const total = data.packages.length;

    for (let i = 0; i < total; i += 2) {
    const pkg1 = data.packages[i];
    const pkg2 = i + 1 < total ? data.packages[i + 1] : null;

    const row = document.createElement('div');
    row.className = 'grid grid-cols-1 md:grid-cols-2 gap-6';

    // Tạo card pkg1
    const card1 = document.createElement('div');
    card1.className = 'p-6 bg-white rounded-xl border';
    card1.innerHTML = renderCard(pkg1);
    row.appendChild(card1);

    // Tạo card pkg2 nếu có
    if (pkg2) {
        const card2 = document.createElement('div');
        card2.className = 'p-6 bg-white rounded-xl border';
        card2.innerHTML = renderCard(pkg2);
        row.appendChild(card2);
    }

    container.appendChild(row);
    }
} catch (err) {
    console.error(err);
    document.getElementById('packages-container').innerHTML =
    '<div class="p-6 bg-white rounded-xl border text-red-500">Lỗi tải dữ liệu!</div>';
}
}

// Hàm render từng card (tương tự pkg_card macro)
function renderCard(pkg) {
let include = '';
pkg['Include'].forEach(item => {
    include += `<li>${item}</li>`;
});

return `
    <h4 class="text-xl font-semibold">${pkg.title}</h4>
    <p class="mt-1 text-gray-600">${pkg['Description']}</p>
    <ul class="mt-2 list-disc list-inside text-gray-700">${include}</ul>
    <p class="mt-2 font-bold">Giá: ${pkg.Price}</p>
`;
}

// Gọi hàm load khi trang load xong
document.addEventListener('DOMContentLoaded', loadPackages);