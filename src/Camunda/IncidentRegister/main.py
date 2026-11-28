import asyncio

from camunda_orchestration_sdk import CamundaAsyncClient, WorkerConfig

from workers import (
    validate_submission, 
    send_incident_report, 
    create_incident_report, 
    assign_reference_number, 
    generate_affected_customers, 
    generate_relevant_providers,
    generate_affected_items,
    send_registration_confirmation,
    request_incident_clarification,
    send_corrected_information,
    notify_reporter_of_closure,
)


async def main():
    print("Connecting to Camunda...")

    async with CamundaAsyncClient() as client:
        await client.get_topology()
        print("Connected to Camunda successfully.")

        client.create_job_worker(
            config=WorkerConfig(
                job_type="incident-validate-submission",
                worker_name="incident-validation-worker",
                job_timeout_milliseconds=30_000,
                max_concurrent_jobs=1,
            ),
            callback=validate_submission,
            execution_strategy="async",
        )

        print("Validation worker started. Waiting for jobs...")

        client.create_job_worker(
            config=WorkerConfig(
                job_type="incident-send-report",
                worker_name="incident-report-sender",
                job_timeout_milliseconds=30_000,
                max_concurrent_jobs=1,
            ),
            callback=send_incident_report,
            execution_strategy="async",
        )

        print("Report sender started. Waiting for jobs...")
        
        client.create_job_worker(
            config=WorkerConfig(
                job_type="incident-create-report",
                worker_name="incident-report-creator",
                job_timeout_milliseconds=30_000,
                max_concurrent_jobs=1,
            ),
            callback=create_incident_report,
            execution_strategy="async",
        )

        print("Report creator started. Waiting for jobs...")
        
        client.create_job_worker(
            config=WorkerConfig(
                job_type = "incident-assign-reference",
                worker_name="incident-reference-worker",
                job_timeout_milliseconds=30_000,
                max_concurrent_jobs=1,
            ),
            callback=assign_reference_number,
            execution_strategy="async",
        )
        
        print("Reference worker started. Waiting for jobs...")
        
        client.create_job_worker(
            config=WorkerConfig(
                job_type="incident-list-customers",
                worker_name="incident-customer-list-worker",
                job_timeout_milliseconds=30_000,
                max_concurrent_jobs=1,
            ),
            callback=generate_affected_customers,
            execution_strategy="async",
        )

        print("Customer list worker started. Waiting for jobs...")
        
        client.create_job_worker(
            config=WorkerConfig(
                job_type="incident-list-providers",
                worker_name="incident-provider-list-worker",
                job_timeout_milliseconds=30_000,
                max_concurrent_jobs=1,
            ),
            callback=generate_relevant_providers,
            execution_strategy="async",
        )

        print("Provider list worker started. Waiting for jobs...")
        
        client.create_job_worker(
            config=WorkerConfig(
                job_type="incident-list-items",
                worker_name="incident-item-list-worker",
                job_timeout_milliseconds=30_000,
                max_concurrent_jobs=1,
            ),
            callback=generate_affected_items,
            execution_strategy="async",
        )

        print("Item list worker started. Waiting for jobs...")
        
        client.create_job_worker(
            config=WorkerConfig(
                job_type="incident-send-confirmation",
                worker_name="incident-confirmation-worker",
                job_timeout_milliseconds=30_000,
                max_concurrent_jobs=1,
            ),
            callback=send_registration_confirmation,
            execution_strategy="async",
        )

        print("Confirmation worker started. Waiting for jobs...")
        
        client.create_job_worker(
            config=WorkerConfig(
                job_type="incident-request-clarification",
                worker_name="incident-clarification-worker",
                job_timeout_milliseconds=30_000,
                max_concurrent_jobs=1,
            ),
            callback=request_incident_clarification,
            execution_strategy="async",
        )

        print("Clarification worker started. Waiting for jobs...")
        
        client.create_job_worker(
            config=WorkerConfig(
                job_type="incident-send-correction",
                worker_name="incident-correction-worker",
                job_timeout_milliseconds=30_000,
                max_concurrent_jobs=1,
            ),
            callback=send_corrected_information,
            execution_strategy="async",
        )

        print("Correction worker started. Waiting for jobs...")
        
        client.create_job_worker(
            config=WorkerConfig(
                job_type="incident-notify-closure",
                worker_name="incident-closure-worker",
                job_timeout_milliseconds=30_000,
                max_concurrent_jobs=1,
            ),
            callback=notify_reporter_of_closure,
            execution_strategy="async",
        )

        print("Closure worker started. Waiting for jobs...")
        
        await client.run_workers()
        



if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Worker stopped.")