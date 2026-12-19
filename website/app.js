
const SUPABASE_URL = "https://tlbjcqacssgpxrofzjbe.supabase.co";
const SUPABASE_KEY = "sb_publishable_kxTvYcj48wy9baIvL3Nnow_SUsUEPvc";

const API_BASE_URL = "https://organizational-syndicate-granted-aquarium.trycloudflare.com";

const supabaseClient = window.supabase.createClient(
  SUPABASE_URL,
  SUPABASE_KEY
);

// HTML elements
const loginForm = document.querySelector("#login-form");
const loginMessage = document.querySelector("#login-message");
const visitorForm = document.querySelector("#visitor-form");
const message = document.querySelector("#message");

const residentHeader = document.querySelector("#resident-header");
const welcomeMessage = document.querySelector("#welcome-message");
const logoutButton = document.querySelector("#logout-button");


// Resident login
loginForm.addEventListener("submit", async (event) => {
  event.preventDefault();

  loginMessage.textContent = "Signing in...";

  const email = document.querySelector("#email").value;
  const password = document.querySelector("#password").value;

  const { data, error } = await supabaseClient.auth.signInWithPassword({
    email: email,
    password: password
  });

  if (error) {
    loginMessage.textContent = "Login failed: " + error.message;
    return;
  }

  try {
    const profileResponse = await fetch(
      `${API_BASE_URL}/resident/profile`,
      {
        headers: {
          "Authorization": "Bearer " + data.session.access_token
        }
      }
    );

    const profile = await profileResponse.json();

    if (!profileResponse.ok) {
      loginMessage.textContent =
        profile.error || "Could not load resident profile.";
      return;
    }

    welcomeMessage.textContent =
      "Welcome, " + profile.resident_name +
      " (" + profile.resident_code + ")";

    residentHeader.hidden = false;
    loginForm.hidden = true;
    visitorForm.hidden = false;
    message.hidden = false;

    await loadVisitorPasses();

  } catch (error) {
    loginMessage.textContent = "Could not connect to the backend.";
    console.error(error);
  }
});


// Resident logout
logoutButton.addEventListener("click", async () => {

  const { error } = await supabaseClient.auth.signOut();

  if (error) {
    alert("Could not log out: " + error.message);
    return;
  }

  residentHeader.hidden = true;
  visitorForm.hidden = true;
  document.querySelector("#visitor-history").hidden = true;

  loginForm.hidden = false;

  loginForm.reset();
  visitorForm.reset();

  welcomeMessage.textContent = "";
  loginMessage.textContent = "You have been logged out.";

  message.hidden = true;
  message.textContent = "";

  const oldQR = document.querySelector("#generated-qr");
  if (oldQR) oldQR.remove();

  const visitorList = document.querySelector("#visitor-list");
  visitorList.replaceChildren();
});


// Load visitor passes belonging to the logged-in resident
async function loadVisitorPasses() {

  const historySection = document.querySelector("#visitor-history");
  const visitorList = document.querySelector("#visitor-list");

  historySection.hidden = false;
  visitorList.textContent = "Loading visitor passes...";

  const { data: { session } } = await supabaseClient.auth.getSession();

  if (!session) {
    visitorList.textContent = "Please sign in again.";
    return;
  }

  try {
    const response = await fetch(
      `${API_BASE_URL}/resident/visitor_passes`,
      {
        headers: {
          "Authorization": "Bearer " + session.access_token
        }
      }
    );

    const result = await response.json();

    if (!response.ok) {
      visitorList.textContent =
        result.error || "Could not load visitor passes.";
      return;
    }

    visitorList.replaceChildren();

    if (result.visitor_passes.length === 0) {
      visitorList.textContent =
        "You have not registered any visitors yet.";
      return;
    }

    result.visitor_passes.forEach((pass) => {

      const card = document.createElement("div");
      card.className = "visitor-card";

      const name = document.createElement("h3");
      name.textContent = pass.visitor_name;

      const details = document.createElement("p");
      details.textContent = "Visit date: " + pass.visit_date;

      const statusBadge = document.createElement("span");
      statusBadge.className = "status-badge";

      if (pass.used_at) {
        statusBadge.textContent = "Used";
        statusBadge.classList.add("used");
      } else if (pass.status === "revoked") {
        statusBadge.textContent = "Revoked";
        statusBadge.classList.add("revoked");
      } else if (new Date(pass.valid_until) < new Date()) {
        statusBadge.textContent = "Expired";
        statusBadge.classList.add("expired");
      } else if (new Date(pass.valid_from) > new Date()) {
        statusBadge.textContent = "Upcoming";
        statusBadge.classList.add("upcoming");
      } else {
        statusBadge.textContent = "Active";
        statusBadge.classList.add("active");
      }

      details.appendChild(document.createTextNode(" | "));
      details.appendChild(statusBadge);

      const validity = document.createElement("p");
      validity.textContent =
        "Valid from: " + new Date(pass.valid_from).toLocaleString() +
        " | Until: " + new Date(pass.valid_until).toLocaleString();

      card.append(name, details, validity);

      // Add revoke button only for active, unused passes
      if (
        pass.status === "active" &&
        !pass.used_at &&
        new Date(pass.valid_until) >= new Date()
      ) {
        const revokeButton = document.createElement("button");
        revokeButton.textContent = "Revoke Pass";

        revokeButton.addEventListener("click", async () => {

          const confirmed = confirm(
            "Are you sure you want to revoke this visitor pass?"
          );

          if (!confirmed) return;

          revokeButton.disabled = true;
          revokeButton.textContent = "Revoking...";

          try {
            const revokeResponse = await fetch(
              `${API_BASE_URL}/resident/visitor_passes/${pass.id}`,
              {
                method: "DELETE",
                headers: {
                  "Authorization": "Bearer " + session.access_token
                }
              }
            );

            const revokeResult = await revokeResponse.json();

            if (!revokeResponse.ok) {
              alert(revokeResult.error || "Could not revoke pass.");
              revokeButton.disabled = false;
              revokeButton.textContent = "Revoke Pass";
              return;
            }

            alert("Visitor pass revoked successfully!");

            await loadVisitorPasses();

          } catch (error) {
            alert("Could not connect to the backend.");
            revokeButton.disabled = false;
            revokeButton.textContent = "Revoke Pass";
          }
        });

        card.appendChild(revokeButton);
      }

      visitorList.appendChild(card);

    });

  } catch (error) {
    visitorList.textContent = "Could not connect to the backend.";
    console.error(error);
  }
}


// Create a visitor pass
visitorForm.addEventListener("submit", async (event) => {
  event.preventDefault();

  message.textContent = "Creating visitor pass...";

  const { data: { session } } = await supabaseClient.auth.getSession();

  if (!session) {
    message.textContent = "Please sign in again.";
    return;
  }

  const visitorName = document.querySelector("#visitor-name").value;
  const visitDate = document.querySelector("#visit-date").value;
  const validFrom = document.querySelector("#valid-from").value;
  const validUntil = document.querySelector("#valid-until").value;

  // Prevent registration of visits in the past
  const today = new Date();

  const todayString =
    today.getFullYear() + "-" +
    String(today.getMonth() + 1).padStart(2, "0") + "-" +
    String(today.getDate()).padStart(2, "0");

  if (visitDate < todayString) {
    message.textContent =
      "Error: You cannot register a visitor for a past date.";
    return;
  }

  // Ensure the validity end time is later than the start time
  const startTime = new Date(validFrom);
  const endTime = new Date(validUntil);

  if (endTime <= startTime) {
    message.textContent =
      "Error: The validity end time must be later than the start time.";
    return;
  }

  try {
    const response = await fetch(
      `${API_BASE_URL}/resident/visitor_passes`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authorization": "Bearer " + session.access_token
        },
        body: JSON.stringify({
          visitor_name: visitorName,
          visit_date: visitDate,
          valid_from: new Date(validFrom).toISOString(),
          valid_until: new Date(validUntil).toISOString()
        })
      }
    );

    const result = await response.json();

    if (!response.ok) {
      message.textContent =
        result.error || "Could not create visitor pass.";
      return;
    }

    message.textContent = "Visitor pass created successfully!";

    const oldQR = document.querySelector("#generated-qr");
    if (oldQR) oldQR.remove();

    const oldDownloadButton = document.querySelector("#generated-qr-download");
    if (oldDownloadButton) oldDownloadButton.remove();

    const qrImage = document.createElement("img");
    qrImage.id = "generated-qr";
    qrImage.src = result.qr_code;
    qrImage.alt = "Visitor QR code";
    qrImage.style.width = "220px";
    qrImage.style.marginTop = "15px";

    const downloadButton = document.createElement("button");
    downloadButton.id = "generated-qr-download";
    downloadButton.textContent = "Download QR Code";
    downloadButton.type = "button";

    downloadButton.addEventListener("click", () => {
      const link = document.createElement("a");
      link.href = result.qr_code;
      link.download = "visitor-qr-code.png";
      link.click();
    });

    message.insertAdjacentElement("afterend", qrImage);
    qrImage.insertAdjacentElement("afterend", downloadButton);

    visitorForm.reset();

    await loadVisitorPasses();

  } catch (error) {
    message.textContent =
      "Could not connect to the backend. Check that the backend is running.";
    console.error(error);
  }
});
