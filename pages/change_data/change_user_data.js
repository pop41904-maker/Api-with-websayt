const url_api_change = "http://localhost:8000/user/data";

document.getElementById('change-btn').addEventListener('click', async () => {
    console.clear()
    const oldData = {
        name: document.getElementById('old-login').value,
        email: document.getElementById('old-email').value,
        password: document.getElementById('old-password').value
    };
    const newData = {
        name: document.getElementById('new-login').value,
        email: document.getElementById('new-email').value,
        password: document.getElementById('new-password').value
    };

    try {
        const response = await fetch(url_api_change, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                UserOldData: oldData,
                UserNewData: newData
            })
        });

        const result = await response.json();
        if (response.ok) {
            console.log(result);
            window.location.href = "../../index.html"; 
        } else {
            console.error("Error: " + (result.detail || "Failed to update profile info."));
        }
    } catch (error) {
        console.error("Network communication failure:", error);
    }
});
