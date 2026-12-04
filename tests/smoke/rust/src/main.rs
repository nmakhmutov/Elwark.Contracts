use prost::Message;

pub mod elwark {
    pub mod common { pub mod v1 { tonic::include_proto!("elwark.common.v1"); } }
    pub mod identity {
        pub mod accounts { pub mod v1 { tonic::include_proto!("elwark.identity.accounts.v1"); } }
        pub mod messaging { pub mod v1 { tonic::include_proto!("elwark.identity.messaging.v1"); } }
        pub mod security { pub mod v1 { tonic::include_proto!("elwark.identity.security.v1"); } }
        pub mod admin { pub mod v1 { tonic::include_proto!("elwark.identity.admin.v1"); } }
        pub mod events { pub mod v1 { tonic::include_proto!("elwark.identity.events.v1"); } }
    }
    pub mod folio { pub mod admin { pub mod v1 { tonic::include_proto!("elwark.folio.admin.v1"); } } }
    pub mod fit { pub mod admin { pub mod v1 { tonic::include_proto!("elwark.fit.admin.v1"); } } }
}

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let args: Vec<_> = std::env::args().collect();
    if args.len() != 3 { return Err("Usage: <input> <output>".into()); }
    let bytes = std::fs::read(&args[1])?;
    let message = elwark::identity::messaging::v1::EnqueueMessageRequest::decode(bytes.as_slice())?;
    if message.account_id.as_ref().map(|a| a.value.as_str()) != Some("9007199254740993")
        || message.idempotency_key != "folio/fixture/1"
        || message.scheduled_at.as_ref().map(|t| (t.seconds, t.nanos)) != Some((1795910400, 123456000))
    {
        return Err("Cross-language semantic contract mismatch".into());
    }
    match message.content.as_ref() {
        Some(elwark::identity::messaging::v1::enqueue_message_request::Content::Email(email))
            if email.subject == "Folio license"
                && email.text == "Your license is ready."
                && email.html.as_deref() == Some("<p>Your license is ready.</p>") => {},
        _ => return Err("Typed content mismatch".into()),
    }
    std::fs::write(&args[2], message.encode_to_vec())?;
    println!("Rust contract smoke passed.");

    Ok(())
}
