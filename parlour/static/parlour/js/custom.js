document.addEventListener("DOMContentLoaded", function () {
  document.querySelectorAll(".flash-toast").forEach(function (toast) {
    window.setTimeout(function () {
      toast.style.transition = "opacity 0.3s ease";
      toast.style.opacity = "0";
      window.setTimeout(function () {
        toast.remove();
      }, 300);
    }, 3000);
  });
});
