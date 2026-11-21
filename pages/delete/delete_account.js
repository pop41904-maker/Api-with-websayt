const url_api = "http://localhost:8000/user";
// Element page
const block_data = document.querySelector(".Form-Data");
const header_text = document.querySelector(".Header-Text");
// Button
const button = document.querySelector(".Button");

// Class Form
class DataUser{
    constructor(name, email, password){
        this.name = name;
        this.email = email;
        this.password = password;
    }
}

async function sendDataOnServer(JSONParam, url) {
    let response = await fetch(url, {
        method: "DELETE",
        headers: {"Content-Type": "application/json"},
        body: JSONParam,
    })

    if(!response.ok){
        throw new Error("Error server");
    }
    
    return await response.json();
}

button.addEventListener("click", async (el) => {
    console.clear()
    el.preventDefault()
    const input_name = document.querySelectorAll(".Input-Data")[0].value;
    const input_email = document.querySelectorAll(".Input-Data")[1].value;
    const input_password = document.querySelectorAll(".Input-Data")[2].value;

    const UserData = new DataUser(input_name, input_email, input_password);
    const JSONData = JSON.stringify(UserData);

    await sendDataOnServer(JSONData, url_api)
        .then((answer) => {console.log(answer); window.location.href = "../../index.html";})
        .catch((error) => {console.error(error);});

    return false;
});