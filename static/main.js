// static\main.js

//======================
// Marks Trend
//======================

const marksChart = new Chart(
    document.getElementById("marksChart"),
    {
        type: "line",
        data: {
            labels: semesters,
            datasets: [{
                label: "Marks",
                data: marks,
                fill: false,
                tension: 0.35
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    beginAtZero: false
                }
            }
        }
    }
);



//======================
// SPI Trend
//======================

const spiChart = new Chart(document.getElementById("spiChart"),{

type:"line",

data:{

labels:semesters,

datasets:[{

label:"SPI",

data:spi,

fill:false,

tension:.35

}]

},

options:{

responsive:true,

plugins:{legend:{display:false}},

scales:{

y:{

min:0,

max:10

}

}

}

});

function printResult(){

    document.getElementById("student_hidden").value =
        document.getElementById("studentName").value;

    document.getElementById("college_hidden").value =
        document.getElementById("collegeName").value;

    document.getElementById("marks_graph").value =
        marksChart.toBase64Image();

    document.getElementById("spi_graph").value =
        spiChart.toBase64Image();

    const form=document.querySelector("form");

    form.action="/print";
    form.target="_blank";

    form.submit();

    form.action="/";
    form.target="_self";

}

function populateFields(){

    let text=document.getElementById("quickPaste").value.trim();

    if(text===""){
        return;
    }

    // Replace every separator except decimal point with space
    text=text.replace(/[,\n\r\t;:|\/\\()\[\]{}_-]+/g," ");

    // Split into tokens
    let tokens=text.split(/\s+/).filter(x=>x.length);

    let numbers=tokens.map(Number);

    if(numbers.some(isNaN)){
        alert("Invalid input detected.");
        return;
    }

    // ----------------------------
    // Case 1 : 8 Marks
    // ----------------------------

    if(numbers.length===8 && numbers.every(x=>Number.isInteger(x) && x>10)){

        for(let i=0;i<8;i++)
            document.getElementById("m"+(i+1)).value=numbers[i];
        return;
    }

    // ----------------------------
    // Case 2 : 8 SPI
    // ----------------------------

    if(numbers.length===8 && numbers.every(x=>x>=0 && x<=10)){

        for(let i=0;i<8;i++)
            document.getElementById("s"+(i+1)).value=numbers[i];
        return;
    }

    // ----------------------------
    // Case 3 : 16 values
    // ----------------------------

    if(numbers.length===16){

        // Format A:
        // First 8 marks, last 8 SPI

        let first8Marks =
            numbers.slice(0,8).every(x=>Number.isInteger(x) && x>10);

        let last8Spi =
            numbers.slice(8).every(x=>x>=0 && x<=10);

        if(first8Marks && last8Spi){

            for(let i=0;i<8;i++){
                document.getElementById("m"+(i+1)).value=numbers[i];
                document.getElementById("s"+(i+1)).value=numbers[i+8];
            }

            return;
        }

        // Format B:
        // Mark SPI Mark SPI ...

        let valid=true;

        for(let i=0;i<16;i+=2){

            if(!Number.isInteger(numbers[i]) || numbers[i]<=10){
                valid=false;
                break;
            }

            if(numbers[i+1]<0 || numbers[i+1]>10){
                valid=false;
                break;
            }
        }

        if(valid){

            for(let i=0;i<8;i++){

                document.getElementById("m"+(i+1)).value=numbers[i*2];
                document.getElementById("s"+(i+1)).value=numbers[i*2+1];

            }

            return;
        }
    }
    alert("Invalid input detected.");

}