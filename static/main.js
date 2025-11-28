function updateProgressBar(percent) {
  const bar = document.getElementById("progressBar");
  bar.style.width = percent + "%";
  bar.textContent = percent + "%";

  if (percent < 50) {
    bar.style.backgroundColor = "#ffc107"; // жёлтый
  } else if (percent < 90) {
    bar.style.backgroundColor = "#17a2b8"; // синий
  } else {
    bar.style.backgroundColor = "#28a745"; // зелёный
  }
}

let progressInterval;

window.onload = () => {
  fetch("/progress")
    .then((res) => res.json())
    .then((data) => {
      updateProgressBar(data.percent);
      document.getElementById("status").innerText = data.status;

      const btn = document.getElementById("btn");

      if (data.percent === 0) {
        btn.classList.remove("active"); // кнопка активна
      } else if (data.percent > 0 && data.percent < 100) {
        btn.classList.add("active"); // кнопка заблокирована
        monitorProgress();
      } else if (data.percent === 100) {
        btn.classList.add("active"); // кнопка заблокирована
      }
    })
    .catch(() => {
      document.getElementById("status").innerText = "Ожидание...";
      updateProgressBar(0);
      document.getElementById("btn").classList.remove("active");
    });
};

function startBackup() {
  const btn = document.getElementById("btn");
  btn.classList.add("active");

  fetch("/start-backup", { method: "POST" })
    .then(() => {
      document.getElementById("status").innerText = "Запуск бэкапа...";
      updateProgressBar(1);

      // Увеличиваем задержку, чтобы Python успел установить job_running = True
      setTimeout(() => {
        monitorProgress();
      }, 5000); // 5 секунды
    })
    .catch(() => {
      document.getElementById("status").innerText = "Ошибка запуска бэкапа";
      btn.classList.remove("active");
    });
}

function monitorProgress() {
  clearInterval(progressInterval);
  progressInterval = setInterval(() => {
    fetch("/progress")
      .then((res) => res.json())
      .then((data) => {
        updateProgressBar(data.percent);
        document.getElementById("status").innerText = data.status;

        const btn = document.getElementById("btn");

        if (data.percent === 0) {
          btn.classList.remove("active");
        } else if (data.percent > 0 && data.percent < 100) {
          btn.classList.add("active");
        } else if (data.percent === 100) {
          clearInterval(progressInterval);
          const now = new Date();
          const formatted = now.toLocaleString();
          document.getElementById(
            "status"
          ).innerText = `Бэкап завершён! ${formatted}`;
          btn.classList.add("active");
        }
      })
      .catch(() => {
        clearInterval(progressInterval);
        document.getElementById("status").innerText =
          "Ошибка при получении прогресса";
        document.getElementById("btn").classList.remove("active");
      });
  }, 2000);
}
