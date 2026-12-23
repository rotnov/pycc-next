use std::collections::HashMap;
fn bfs_counts(n: usize) -> i64 {
    let dist = vec![-1i64; n];
    let mut c: HashMap<i64, i64> = HashMap::new();
    for d in &dist { *c.entry(*d).or_insert(0) += 1; }
    *c.values().max().unwrap() + c.len() as i64
}
fn main() { let mut t = 0; for _ in 0..10 { t += bfs_counts(std::hint::black_box(300_000)); } println!("{t}"); }
