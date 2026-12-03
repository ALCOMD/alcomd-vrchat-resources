wit_bindgen::generate!({ world: "extension-v1", generate_all });

use alcomd::extension::types::{ActivationContext, ExtensionError, StopReason};
use exports::alcomd::extension::guest_lifecycle::Guest;

struct Vrchat;

impl Guest for Vrchat {
    fn activate(_: ActivationContext) -> Result<(), ExtensionError> {
        Ok(())
    }

    fn deactivate(_: StopReason) -> Result<(), ExtensionError> {
        Ok(())
    }
}

export!(Vrchat);
