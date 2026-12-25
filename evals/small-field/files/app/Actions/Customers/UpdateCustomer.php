<?php

namespace App\Actions\Customers;

use App\Models\Customer;

class UpdateCustomer
{
    public function handle(Customer $customer, string $name, string $email): void
    {
        $customer->update(['name' => $name, 'email' => strtolower($email)]);
    }
}
