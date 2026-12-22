#[inline(never)]
fn slow(a: i64, b: i64) -> i64 { eprintln!("{a} {b}"); std::process::exit(1) }
fn fib(n: i64) -> i64 { if n < 2 { n } else { let a = fib(n - 1); let b = fib(n - 2); match a.checked_add(b) { Some(v) => v, None => slow(a, b) } } }
fn main() { println!("{}", fib(std::hint::black_box(32))); }
