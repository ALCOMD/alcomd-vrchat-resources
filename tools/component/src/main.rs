use std::env;
use std::fs;
use std::io::Write;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut arguments = env::args_os().skip(1);
    let module = arguments.next().ok_or("missing core WASM path")?;
    let output = arguments.next().ok_or("missing component output path")?;
    if arguments.next().is_some() {
        return Err("unexpected component argument".into());
    }

    let component = wit_component::ComponentEncoder::default()
        .module(&fs::read(module)?)?
        .validate(true)
        .encode()?;
    let mut file = fs::File::create_new(output)?;
    file.write_all(&component)?;
    Ok(())
}
