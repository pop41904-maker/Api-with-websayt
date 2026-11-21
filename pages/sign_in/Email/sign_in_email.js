const url_api = "http://localhost:8000/user/email";
// Element page
const block_data = document.querySelector(".Form-Data");
const header_text = document.querySelector(".Header-Text");
// Button
const button = document.querySelector(".Button");

class DataPage{
    constructor(email, password){
        this.email = email;
        this.password = password;
    };
};

async function getData(JSONDataPage) {
    let response = await fetch(url_api, {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSONDataPage,
    });

    if(!response.ok){
        throw new Error("Error server");
    }
    
    return await response.json();
};

button.addEventListener("click", async (el) => {
    console.clear();
    el.preventDefault();
    const text_email = document.querySelectorAll(".Input-Data")[0].value;
    const text_password = document.querySelectorAll(".Input-Data")[1].value;
    const JSONdata = JSON.stringify(new DataPage(text_email, text_password));

    await getData(JSONdata)
    .then((response) => {
        console.log(response);
        window.location.href = "../../../index.html";
    })
    .catch((error) => {
        console.log(error);
    });
});