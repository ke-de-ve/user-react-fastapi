const greet = (name: string): string => {
    return `Hello, ${name}!`;
}

const greetShort = (name: string): string => `Hello, ${name}!`;


const greetVoid = (name: string): void => {
    console.log(`Hello, ${name}!`);
}

function greetVoid2(name: string): void {
    console.log(`Hello, ${name}!`);
}

console.log(greet('Tim'));
console.log(greetShort('Alice'));
greetVoid('Bob');
