using Elwark.Contracts.Common.V1;
using Elwark.Contracts.Identity.Messaging.V1;
using Google.Protobuf;
using Google.Protobuf.WellKnownTypes;

if (args.Length != 2)
    throw new ArgumentException("Usage: write|verify <message-file>");

if (args[0] == "write")
{
    var request = new EnqueueMessageRequest
    {
        AccountId = new AccountId { Value = "9007199254740993" },
        SourceMessageId = "019b0000-0000-7000-8000-000000000001",
        IdempotencyKey = "folio/fixture/1",
        SourceOccurredAt = new Timestamp { Seconds = 1795910400, Nanos = 123456000 },
        ChannelCode = "sms",
        FolioLicenseIssued = new FolioLicenseIssuedV1
        {
            LicenseId = new ResourceId { Value = "019b0000-0000-7000-8000-000000000002" },
            ProductName = "Folio",
            MajorVersion = 1
        }
    };
    File.WriteAllBytes(args[1], request.ToByteArray());
}
else if (args[0] == "verify")
{
    var request = EnqueueMessageRequest.Parser.ParseFrom(File.ReadAllBytes(args[1]));
    if (request.AccountId.Value != "9007199254740993" || request.ChannelCode != "sms" ||
        !request.HasChannelCode || request.SourceOccurredAt.Nanos != 123456000 ||
        request.PayloadCase != EnqueueMessageRequest.PayloadOneofCase.FolioLicenseIssued ||
        request.FolioLicenseIssued.ProductName != "Folio" || request.FolioLicenseIssued.MajorVersion != 1)
        throw new InvalidDataException("Cross-language semantic contract mismatch.");
}
else
    throw new ArgumentException("Unknown smoke operation.");

Console.WriteLine(".NET contract smoke passed.");
