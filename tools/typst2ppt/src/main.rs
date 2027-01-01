use std::process::ExitCode;

use typst2ppt::cli::{help_text, parse_args, CliAction};
use typst2ppt::compile_typst_to_ppt;

fn main() -> ExitCode {
    match parse_args(std::env::args()) {
        Ok(CliAction::Help) => {
            print!("{}", help_text());
            ExitCode::SUCCESS
        }
        Ok(CliAction::Run(args)) => match compile_typst_to_ppt(&args) {
            Ok(report) => {
                println!(
                    "typst2ppt: собрано {} слайдов ({:.2}x{:.2} см, {} PPI) -> {} ({} байт)",
                    report.slides,
                    report.width_cm,
                    report.height_cm,
                    report.ppi,
                    args.output.display(),
                    report.ppt_bytes
                );
                ExitCode::SUCCESS
            }
            Err(err) => {
                eprintln!("typst2ppt ошибка: {err}");
                ExitCode::FAILURE
            }
        },
        Err(err) => {
            eprintln!("typst2ppt: {err}\n\n{}", help_text());
            ExitCode::FAILURE
        }
    }
}
