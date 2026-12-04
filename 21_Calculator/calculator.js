class Calculator {
    constructor() {
        this.currentOperand = '';
        this.previousOperand = '';
        this.operation = undefined;
    }

    add(digit) {
        if (digit === '.' && this.currentOperand.includes('.')) return;
        this.currentOperand = this.currentOperand.toString() + digit.toString();
    }

    sqrt() {
        this.currentOperand = Math.sqrt(Number(this.currentOperand)).toString();
    }

    getDisplayNumber(number) {
        const stringNumber = number.toString();
        const integerDigits = parseFloat(stringNumber.split('.')[0]);
        const decimalDigits = stringNumber.split('.')[1];
        let integerDisplay;
    }
}
