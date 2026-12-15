/**
 * Room availability checks, reservation submission, and booking cancellations via Django JSON APIs.
 */
(function () {
  document.addEventListener("DOMContentLoaded", function () {
    const bookingForm = document.getElementById("bookingForm");
    const checkBtn = document.getElementById("checkAvailabilityBtn");
    const previewBox = document.getElementById("availabilityPreview");
    const feedbackBox = document.getElementById("bookingFeedback");
    const tableBody = document.getElementById("bookingsTableBody");

    function showFeedback(message, isError) {
      if (!feedbackBox) return;
      feedbackBox.hidden = false;
      feedbackBox.textContent = message;
      feedbackBox.className = "feedback-banner " + (isError ? "is-error" : "is-success");
    }

    async function checkAvailability() {
      const checkIn = document.getElementById("bookCheckIn").value;
      const checkOut = document.getElementById("bookCheckOut").value;
      const guests = document.getElementById("bookGuests").value;
      const roomType = document.getElementById("bookRoomType").value;
      if (!previewBox) return;

      try {
        const params = new URLSearchParams({
          check_in: checkIn,
          check_out: checkOut,
          guests: guests,
          room_type: roomType,
        });
        const data = await window.HotelConcierge.apiRequest("/api/rooms/availability/?" + params.toString());
        previewBox.hidden = false;
        if (data.available_count === 0) {
          previewBox.textContent = "No rooms of this category are open for the selected dates. Please try different dates or another category.";
        } else {
          const sample = data.rooms[0];
          previewBox.textContent = `${data.available_count} room(s) available (e.g. Room #${sample.room_number}) — ${sample.nights} night(s), Total: INR ${sample.total_price}.`;
        }
      } catch (err) {
        showFeedback(err.message, true);
      }
    }

    if (checkBtn) {
      checkBtn.addEventListener("click", checkAvailability);
    }

    if (bookingForm) {
      bookingForm.addEventListener("submit", async function (event) {
        event.preventDefault();
        const payload = {
          check_in: document.getElementById("bookCheckIn").value,
          check_out: document.getElementById("bookCheckOut").value,
          guests: Number(document.getElementById("bookGuests").value),
          room_type: document.getElementById("bookRoomType").value,
          special_requests: document.getElementById("bookSpecialRequests").value,
        };

        try {
          const data = await window.HotelConcierge.apiRequest("/api/bookings/", {
            method: "POST",
            body: JSON.stringify(payload),
          });
          showFeedback(data.message, false);
          if (tableBody && data.booking) {
            const b = data.booking;
            const tr = document.createElement("tr");
            tr.dataset.ref = b.booking_reference;
            tr.innerHTML = `
              <td class="mono">${b.booking_reference}</td>
              <td>${b.room_category} (#${b.room_number})</td>
              <td class="mono">${b.check_in} &rarr; ${b.check_out}</td>
              <td class="mono">INR ${Math.round(b.total_price)}</td>
              <td><span class="status-text status-confirmed">Confirmed</span></td>
              <td><button type="button" class="btn btn-danger-outline btn-xs js-cancel-booking" data-ref="${b.booking_reference}">Cancel</button></td>
            `;
            tableBody.prepend(tr);
            const emptyMsg = document.getElementById("noBookingsMsg");
            if (emptyMsg) emptyMsg.remove();
          } else {
            window.location.reload();
          }
        } catch (err) {
          showFeedback(err.message, true);
        }
      });
    }

    // Quick-book buttons on rooms.html
    document.querySelectorAll(".js-quick-book").forEach(function (btn) {
      btn.addEventListener("click", async function () {
        btn.disabled = true;
        try {
          const data = await window.HotelConcierge.apiRequest("/api/bookings/", {
            method: "POST",
            body: JSON.stringify({
              room_id: Number(btn.dataset.roomId),
              check_in: btn.dataset.checkIn,
              check_out: btn.dataset.checkOut,
              guests: Number(btn.dataset.guests),
            }),
          });
          btn.textContent = "Confirmed: " + data.booking.booking_reference;
        } catch (err) {
          btn.disabled = false;
          btn.textContent = "Retry (" + err.message + ")";
        }
      });
    });

    // Delegate cancellation clicks
    document.addEventListener("click", async function (event) {
      const cancelBtn = event.target.closest(".js-cancel-booking");
      if (!cancelBtn) return;

      const ref = cancelBtn.dataset.ref;
      cancelBtn.disabled = true;
      try {
        const data = await window.HotelConcierge.apiRequest("/api/bookings/cancel/", {
          method: "POST",
          body: JSON.stringify({ booking_reference: ref }),
        });
        showFeedback(data.message, false);
        const row = cancelBtn.closest("tr");
        if (row) {
          const statusCell = row.querySelector(".status-text");
          if (statusCell) {
            statusCell.textContent = "Cancelled";
            statusCell.className = "status-text status-cancelled";
          }
          cancelBtn.replaceWith(document.createTextNode("—"));
        }
      } catch (err) {
        cancelBtn.disabled = false;
        showFeedback(err.message, true);
      }
    });
  });
})();
