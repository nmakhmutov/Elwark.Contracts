use prost::Message;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
        .join("../../../.artifacts/contracts.binpb");
    println!("cargo:rerun-if-changed={}", path.display());
    let descriptors = prost_types::FileDescriptorSet::decode(std::fs::read(path)?.as_slice())?;
    tonic_prost_build::configure().compile_fds(descriptors)?;

    Ok(())
}
