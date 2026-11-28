// CampusEvents Client-side Interactions

document.addEventListener('DOMContentLoaded', () => {
  // 1. User Profile Pill Dropdown Toggle
  const userPill = document.getElementById('userPillBtn');
  const userDropdown = document.getElementById('userDropdownMenu');

  if (userPill && userDropdown) {
    userPill.addEventListener('click', (e) => {
      e.stopPropagation();
      userDropdown.classList.toggle('active');
      if (notificationDropdown) notificationDropdown.classList.remove('active');
    });
  }

  // 2. Notification Bell Dropdown Toggle
  const notificationBtn = document.getElementById('notificationBellBtn');
  const notificationDropdown = document.getElementById('notificationDropdownMenu');

  if (notificationBtn && notificationDropdown) {
    notificationBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      notificationDropdown.classList.toggle('active');
      if (userDropdown) userDropdown.classList.remove('active');
    });
  }

  // Close menus when clicking outside
  document.addEventListener('click', (e) => {
    if (userDropdown && !userDropdown.contains(e.target) && !userPill.contains(e.target)) {
      userDropdown.classList.remove('active');
    }
    if (notificationDropdown && !notificationDropdown.contains(e.target) && !notificationBtn.contains(e.target)) {
      notificationDropdown.classList.remove('active');
    }
  });

  // 3. Category Filter Dropdown Change
  const categorySelect = document.getElementById('categoryFilterSelect');
  if (categorySelect) {
    categorySelect.addEventListener('change', (e) => {
      const selected = e.target.value;
      const url = new URL(window.location.href);
      if (selected && selected !== 'All') {
        url.searchParams.set('category', selected);
      } else {
        url.searchParams.delete('category');
      }
      window.location.href = url.toString();
    });
  }
});
