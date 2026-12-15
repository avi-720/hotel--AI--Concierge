/**
 * Guest request form submission and dashboard booking cancellation handler.
 */
(function () {
  document.addEventListener("DOMContentLoaded", function () {
    const requestForm = document.getElementById("guestRequestForm");
    const requestFeedback = document.getElementById("requestFeedback");
    const requestsTableBody = document.getElementById("requestsTableBody");

    function showRequestFeedback(message, isError) {
      if (!requestFeedback) return;
      requestFeedback.hidden = false;
      requestFeedback.textContent = message;
      requestFeedback.className = "feedback-banner " + (isError ? "is-error" : "is-success");
    }

    if (requestForm) {
      requestForm.addEventListener("submit", async function (event) {
        event.preventDefault();
        const payload = {
          room_number: document.getElementById("reqRoomOrBooking").value,
          request_type: document.getElementById("reqType").value,
          priority: document.getElementById("reqPriority").value,
          description: document.getElementById("reqDescription").value,
        };

        try {
          const data = await window.HotelConcierge.apiRequest("/api/guest-requests/", {
            method: "POST",
            body: JSON.stringify(payload),
          });
          showRequestFeedback(data.message, false);
          document.getElementById("reqDescription").value = "";

          if (requestsTableBody && data.request) {
            const emptyRow = document.getElementById("emptyRequestsRow");
            if (emptyRow) emptyRow.remove();

            const r = data.request;
            const tr = document.createElement("tr");
            tr.innerHTML = `
              <td class="mono">${r.request_id}</td>
              <td class="mono">${r.room_number}</td>
              <td>${r.request_type_label}</td>
              <td>${r.description}</td>
              <td><span class="status-text status-${r.status}">${r.status_label}</span></td>
              <td class="mono">Just now</td>
            `;
            requestsTableBody.prepend(tr);
          }
        } catch (err) {
          showRequestFeedback(err.message, true);
        }
      });
    }

    // Also allow dashboard booking cancellations
    document.querySelectorAll(".js-cancel-booking").forEach(function (btn) {
      btn.addEventListener("click", async function () {
        const ref = btn.dataset.ref;
        btn.disabled = true;
        try {
          await window.HotelConcierge.apiRequest("/api/bookings/cancel/", {
            method: "POST",
            body: JSON.stringify({ booking_reference: ref }),
          });
          window.location.reload();
        } catch (err) {
          btn.disabled = false;
          btn.textContent = err.message;
        }
      });
    });
  });
})();
