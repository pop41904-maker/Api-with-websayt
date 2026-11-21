const url_api = "http://localhost:8000/user";
// Page elements
const block_data = document.querySelector(".Form-Data");
const header_text = document.querySelector(".Header-Text");
const button = document.querySelector(".Button");

// User data structure
class DataUser {
    constructor(name, email, password) {
        this.name = name;
        this.email = email;
        this.password = password;
    }
}

// Field validation rules
function checkDataUser(fieldName, fieldEmail, fieldPassword, fieldCheckPassword) {
    if (!fieldName.trim() || !fieldEmail.trim() || !fieldPassword || !fieldCheckPassword) { console.error("Error: All fields are required."); return false; }
    if (fieldName.length < 2 || fieldName.length > 18) { console.error("Error: Name must be between 2 and 18 characters."); return false; }
    if (!fieldEmail.includes("@") || fieldEmail.indexOf("@") === 0 || fieldEmail.slice(-1) === "@") { console.error("Error: Invalid email format."); return false; }
    if (fieldPassword.length < 6) { console.error("Error: Password must be at least 6 characters long."); return false; }
    if (fieldPassword !== fieldCheckPassword) { console.error("Error: Passwords do not match."); return false; }
        
    return true;
}

// API request handler
async function sendDataOnServer(JSONParam, url) {
    const response = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSONParam,
    });

    let resultData;
    try {
        resultData = await response.json();
    } catch(e) { 
        resultData = { message: "Server response parsing failed" };
    }

    if (!response.ok) { 
        throw new Error(resultData.message || `Server error: ${response.status}`); 
    }
    return resultData;
}

// Click event listener
button.addEventListener("click", async (event) => {
    event.preventDefault();
    const inputs = document.querySelectorAll(".Input-Data");
    const input_name = inputs[0].value;
    const input_email = inputs[1].value;
    const input_password = inputs[2].value;
    const input_check_password = inputs[3].value;

    // Validation check
    const isValid = checkDataUser(input_name, input_email, input_password, input_check_password);

    if (isValid) {
        const userData = new DataUser(input_name, input_email, input_password);
        const jsonData = JSON.stringify(userData);

        try {
            const answer = await sendDataOnServer(jsonData, url_api);
            console.log("Success:", answer);
            window.location.href = "../../index.html"; 
        } catch (error) {
            console.error("Registration failed:", error);
        }
    }
});
