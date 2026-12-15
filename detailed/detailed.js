// 為分頁標籤內容加上標題，列印時顯示
document$.subscribe(() => {
  document.querySelectorAll(".tabbed-set").forEach((set) => {
    const labels = set.querySelectorAll(".tabbed-labels > label");
    set.querySelectorAll(".tabbed-block").forEach((block, i) => {
      if (labels[i]) block.dataset.printLabel = labels[i].textContent.trim();
    });
  });
  document.querySelectorAll("details").forEach((d) => (d.open = true));
});
